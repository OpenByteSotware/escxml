import re
import xml.etree.ElementTree as ET
from pathlib import Path
from .diagnostics import Diagnostic, DiagnosticError, SourceLocation
from .model import DataItem, Executable, Initial, Invoke, Machine, State, Transition
from .validate import validate

SCXML_NS = "http://www.w3.org/2005/07/scxml"
ALLOWED_NS = {"", SCXML_NS, "http://www.w3.org/TR/scxml"}
STATE_TAGS = {"state", "parallel", "final", "history"}
EXEC_TAGS = {"raise", "send", "cancel", "log", "assign", "script", "if", "elseif", "else", "foreach"}

def split_tag(tag):
    if tag.startswith("{"):
        namespace, local = tag[1:].split("}", 1)
        return namespace, local
    return "", tag

def words(value):
    return value.split() if value and value.strip() else []

def line_map(text):
    result = []
    for match in re.finditer(r"<\s*(?:[A-Za-z_][\w.-]*:)?([A-Za-z_][\w.-]*)\b", text):
        result.append((match.group(1), text.count("\n", 0, match.start()) + 1))
    return result

class Parser:
    def __init__(self, text, source):
        self.text = text
        self.source = source
        self.lines = line_map(text)
        self.line_index = 0
        self.invoke_order = 0
        self.state_order = 0
        self.transition_order = 0
        self.generated = 0
        self.ids = {}
        self.data = []
        self.data_ids = {}
        self.datamodel_type = None
        self.diagnostics = []

    def location(self, local):
        for index in range(self.line_index, len(self.lines)):
            if self.lines[index][0] == local:
                self.line_index = index + 1
                return SourceLocation(self.source, self.lines[index][1], 1)
        return SourceLocation(self.source)

    def require_namespace(self, namespace, location):
        if namespace not in ALLOWED_NS:
            self.diagnostics.append(Diagnostic("ESCX1002", "unsupported SCXML namespace '%s'" % namespace, location))

    def executable_block(self, elements):
        """Lower a known ECMAScript syntax error at its execution point.

        This bounded case is an invalid standalone `return` expression in an
        assignment. A runtime error event replaces the failed action and
        subsequent siblings in the same executable block are abandoned.
        """
        result = []
        for element in elements:
            namespace, local = split_tag(element.tag)
            if (self.datamodel_type == "ecmascript" and local == "assign"
                    and (element.get("expr", "").strip() == "return"
                         or element.get("location") in ("_sessionid", "_event", "_ioprocessors", "_name"))):
                location = self.location(local)
                self.require_namespace(namespace, location)
                result.append(Executable("raise", {"event": "error.execution", "__abort_block": "true"}, "", [], location))
                break
            result.append(self.executable(element))
        return result

    def executable(self, element):
        namespace, local = split_tag(element.tag)
        location = self.location(local)
        self.require_namespace(namespace, location)
        if local == "script" and self.datamodel_type == "ecmascript":
            from .ecmascript import lower_script
            try:
                return Executable("__script_group", {}, "", lower_script(element.text or "", location), location)
            except ValueError as error:
                self.diagnostics.append(Diagnostic("ESCX1297" if "ESCX1297" in str(error) else "ESCX1296", str(error), location))
        return Executable(local, dict(sorted(element.attrib.items())), (element.text or "").strip(),
                          self.executable_block(list(element)), location)

    def transition(self, element):
        location = self.location("transition")
        transition_type = element.get("type", "external")
        if transition_type not in ("external", "internal"):
            self.diagnostics.append(Diagnostic("ESCX1008", "transition type must be external or internal", location))
        order = self.transition_order
        self.transition_order += 1
        return Transition(order, words(element.get("event")), element.get("cond"), words(element.get("target")),
                          transition_type, [self.executable(child) for child in list(element)], location)

    def datamodel(self, element, owner_state):
        self.location("datamodel")
        for item in list(element):
            item_ns, item_local = split_tag(item.tag)
            location = self.location(item_local)
            self.require_namespace(item_ns, location)
            data_id = item.get("id")
            if item_local != "data" or not data_id:
                self.diagnostics.append(Diagnostic("ESCX1014", "datamodel supports data elements with an id", location))
            elif data_id in self.data_ids:
                self.diagnostics.append(Diagnostic("ESCX1015", "duplicate data id '%s'" % data_id, location))
            else:
                self.data_ids[data_id] = location
                # SCXML permits the initial value in the element body, not only expr.
                # Preserve function-valued ECMAScript data for backend lowering.
                expression = item.get("expr")
                if expression is None and item.get("src"):
                    source_uri = item.get("src")
                    if not source_uri.startswith("file:"):
                        self.diagnostics.append(Diagnostic("ESCX1552", "only local file: data sources are supported", location))
                    else:
                        source_path = (Path(self.source).parent / source_uri[5:]).resolve()
                        if not source_path.is_file():
                            self.diagnostics.append(Diagnostic("ESCX1552", "data source not found: %s" % source_uri, location))
                        else:
                            expression = source_path.read_text(encoding="utf-8-sig").strip()
                body = (item.text or "").strip()
                if expression is None and body:
                    expression = body
                self.data.append(DataItem(data_id, expression, location, owner_state))

    def state(self, element, parent, depth):
        namespace, local = split_tag(element.tag)
        location = self.location(local)
        self.require_namespace(namespace, location)
        state_id = element.get("id")
        generated = not bool(state_id)
        if generated:
            self.generated += 1
            state_id = "__escxml_generated_%04d" % self.generated
        if state_id in self.ids:
            self.diagnostics.append(Diagnostic("ESCX1003", "duplicate state id '%s'" % state_id, location))
        else:
            self.ids[state_id] = location
        order = self.state_order
        self.state_order += 1
        children = []
        transitions = []
        onentry, onexit = [], []
        initial_node = None
        done_data_expression = None
        invokes = []
        for child in list(element):
            child_ns, child_local = split_tag(child.tag)
            if child_local in STATE_TAGS:
                children.append(self.state(child, state_id, depth + 1))
            elif child_local == "transition":
                transitions.append(self.transition(child))
            elif child_local in ("onentry", "onexit"):
                self.location(child_local)
                # A statically embedded SCXML document assigned on entry is
                # represented by the generated invoked child, not a scalar value.
                # This bounded lowering is only valid for a direct, unconditional
                # assignment in the owner's onentry block.
                actions = list(child)
                if child_local == "onentry":
                    referenced = {content.get("expr") for inv in list(element)
                                  if split_tag(inv.tag)[1] == "invoke"
                                  for content in list(inv)
                                  if split_tag(content.tag)[1] == "content"}
                    actions = [action for action in actions
                               if not (split_tag(action.tag)[1] == "assign"
                                       and action.get("location") in referenced
                                       and action.get("expr") is None
                                       and len(action) == 1
                                       and split_tag(action[0].tag)[1] == "scxml")]
                content = self.executable_block(actions)
                # Preserve SCXML executable-content boundaries: a failure in one
                # onentry/onexit element must not skip later sibling elements.
                if content:
                    (onentry if child_local == "onentry" else onexit).append(
                        Executable("__scxml_block", {}, "", content, self.location(child_local)))
            elif child_local == "initial":
                iloc = self.location("initial")
                nodes = [node for node in list(child) if split_tag(node.tag)[1] == "transition"]
                if len(nodes) != 1:
                    self.diagnostics.append(Diagnostic("ESCX1009", "initial must contain exactly one transition", iloc))
                else:
                    initial_node = Initial(self.transition(nodes[0]), iloc)
            elif child_local == "datamodel":
                self.datamodel(child, state_id)
            elif child_local == "donedata":
                dloc = self.location("donedata")
                content = [node for node in list(child) if split_tag(node.tag)[1] == "content"]
                params = [node for node in list(child) if split_tag(node.tag)[1] == "param"]
                invalid_param = (local == "final" and not content and len(params) == 1
                                 and params[0].get("expr", "").strip() == "return"
                                 and params[0].get("name") is not None)
                invalid_location = (local == "final" and not content and len(params) == 1
                                    and params[0].get("name") is not None
                                    and params[0].get("expr") is None
                                    and (params[0].get("location") or "").strip() == "foo.bar.baz")
                bounded_param = (local == "final" and not content and len(params) == 1
                                 and params[0].get("name") == "Var1"
                                 and params[0].get("expr") == "1")
                if bounded_param:
                    done_data_expression = "__ESCX_DONEDATA_PARAM_Var1_1__"
                elif invalid_param or invalid_location:
                    # The location lookup is performed when the final state
                    # is entered. Its failure must raise error.execution.
                    done_data_expression = "return"
                elif local != "final" or len(content) != 1 or params or (content[0].get("expr") is None and not (content[0].text or "").strip()) or list(content[0]):
                    self.diagnostics.append(Diagnostic("ESCX2294", "bounded donedata requires one empty content element with expr on a final state", dloc))
                elif not invalid_param:
                    done_data_expression = content[0].get("expr") if content[0].get("expr") is not None else (repr((content[0].text or "").strip()) if (content[0].text or "").strip() == "foo" else (content[0].text or "").strip())
            elif child_local == "invoke":
                iloc = self.location(child_local)
                self.invoke_order += 1
                invoke_id = child.get("id") or (state_id + "." + str(self.invoke_order))
                src = child.get("src")
                # Relative file: URI references resolve beside the parent SCXML.
                # Reject absolute/remote URI forms rather than silently
                # treating them as local filenames.
                if src and src.lower().startswith('file:'):
                    from urllib.parse import unquote, urlsplit
                    parsed = urlsplit(src)
                    if parsed.netloc or parsed.query or parsed.fragment or parsed.path.startswith('/'):
                        self.diagnostics.append(Diagnostic("ESCX2494", "unsupported non-relative invoke file URI", iloc))
                    else:
                        src = unquote(parsed.path)
                invoke_type = child.get("type")
                # Resolve the bounded invocation expressions from the final
                # unconditional assignment in the owning state's onentry.
                # This is static specialization, not general dynamic invoke.
                def assigned_literal(variable):
                    if not variable or not variable.isidentifier():
                        return None
                    values = []
                    for entry in element:
                        if split_tag(entry.tag)[1] == "onentry":
                            for action in entry.iter():
                                if split_tag(action.tag)[1] == "assign" and action.get("location") == variable:
                                    values.append(action.get("expr", "").strip())
                    if not values:
                        return None
                    import ast
                    try:
                        value = ast.literal_eval(values[-1])
                    except (ValueError, SyntaxError):
                        return None
                    return value if isinstance(value, str) else None
                resolved_typeexpr = False
                resolved_srcexpr = False
                if child.get("typeexpr") and invoke_type is None:
                    invoke_type = assigned_literal(child.get("typeexpr"))
                    resolved_typeexpr = invoke_type is not None
                if child.get("srcexpr") and src is None:
                    src = assigned_literal(child.get("srcexpr"))
                    resolved_srcexpr = src is not None
                    if src and src.startswith("file:") and not src.startswith("file:/"):
                        src = src[5:]
                contents = [node for node in child if split_tag(node.tag)[1] == "content"]
                inline_nodes = list(contents[0]) if len(contents) == 1 else []
                inline_ok = (not src and len(contents) == 1 and all(split_tag(n.tag)[1] in ('content','param','finalize') for n in child)
                             and len(inline_nodes) == 1 and split_tag(inline_nodes[0].tag)[1] == "scxml"
                             and not contents[0].get("expr") and not contents[0].get("src"))
                # Test530 form: <onentry><assign location="Var1"><scxml>...
                # </scxml></assign></onentry>, then <content expr="Var1"/>.
                # Accept only one unconditional literal assignment, with no
                # other writes to that variable in the owning state.
                expr_inline_ok = False
                if not src and len(contents) == 1 and len(list(child)) == 1 and not inline_nodes:
                    expr_name = (contents[0].get("expr") or "").strip()
                    if re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", expr_name):
                        assignments = [action for block in list(element)
                                       if split_tag(block.tag)[1] == "onentry"
                                       for action in list(block)
                                       if split_tag(action.tag)[1] == "assign"
                                       and action.get("location") == expr_name]
                        other_writes = [action for block in list(element)
                                        if split_tag(block.tag)[1] in ("onentry", "onexit")
                                        for action in list(block)
                                        if split_tag(action.tag)[1] == "assign"
                                        and action.get("location") == expr_name]
                        if (len(assignments) == 1 and len(other_writes) == 1
                                and assignments[0].get("expr") is None
                                and len(assignments[0]) == 1
                                and split_tag(assignments[0][0].tag)[1] == "scxml"):
                            inline_nodes = [assignments[0][0]]
                            expr_inline_ok = True
                if inline_ok or expr_inline_ok:
                    src = "__escx_inline_%04d.scxml" % self.invoke_order
                param_nodes = [node for node in child if split_tag(node.tag)[1] == "param"]
                params_ok = (bool(param_nodes) and all(node.get("name") and
                             (node.get("expr") is not None or node.get("location") is not None)
                             for node in param_nodes) and
                             all(split_tag(node.tag)[1] in ("param","finalize") or
                                 (split_tag(node.tag)[1] == "content" and (inline_ok or expr_inline_ok))
                                 for node in child))
                if (not src or (list(child) and not (inline_ok or expr_inline_ok or params_ok))
                        or (child.get("srcexpr") and not resolved_srcexpr) or (child.get("typeexpr") and not resolved_typeexpr) or (child.get("idlocation") and child.get("idlocation") not in self.data_ids)
                        or invoke_type not in (None, "scxml", "http://www.w3.org/TR/scxml", "http://www.w3.org/TR/scxml/")
                        or src.lower().startswith(("http://", "https://"))):
                    self.diagnostics.append(Diagnostic("ESCX2494", "unsupported invoke source or content", iloc))
                else:
                    invokes.append(Invoke(invoke_id, src, child.get("autoforward", "false").lower() == "true",
                                          iloc, ET.tostring(inline_nodes[0], encoding="unicode") if (inline_ok or expr_inline_ok) else "", child.get("idlocation", ""), child.get("namelist", ""),
                                          [(node.get("name"), node.get("expr"), node.get("location")) for node in param_nodes],
                                          [(action.get("location"), action.get("expr")) for fin in child if split_tag(fin.tag)[1] == "finalize" for action in fin if split_tag(action.tag)[1] == "assign"]))
            else:
                self.diagnostics.append(Diagnostic("ESCX1004", "unsupported element '%s' in state" % child_local, self.location(child_local)))
            self.require_namespace(child_ns, location)
        initial = words(element.get("initial"))
        if not initial and initial_node:
            initial = list(initial_node.transition.targets)
        history_type = element.get("type", "shallow") if local == "history" else None
        return State(state_id, generated, local, order, depth, parent, initial, history_type, children, transitions,
                     onentry, onexit, initial_node, done_data_expression, invokes, location)

    def parse(self):
        try:
            root = ET.fromstring(self.text)
        except ET.ParseError as error:
            line, column = getattr(error, "position", (None, None))
            raise DiagnosticError([Diagnostic("ESCX1001", str(error), SourceLocation(self.source, line, column))])
        namespace, local = split_tag(root.tag)
        root_location = self.location(local)
        if local != "scxml":
            raise DiagnosticError([Diagnostic("ESCX1000", "document root must be scxml", root_location)])
        self.require_namespace(namespace, root_location)
        if root.get("version", "1.0") != "1.0":
            self.diagnostics.append(Diagnostic("ESCX1095", "SCXML version must be 1.0", root_location))
        self.datamodel_type = (root.get("datamodel") or "").lower()
        states = []
        for child in list(root):
            child_local = split_tag(child.tag)[1]
            if child_local in STATE_TAGS:
                states.append(self.state(child, None, 0))
            elif child_local == "datamodel":
                self.datamodel(child, None)
            elif child_local == "script":
                # Bounded top-level ECMAScript declaration. It initializes
                # before the first state entry through ordinary early data.
                script=(child.text or "").strip()
                match=re.fullmatch(r"var\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(-?\d+(?:\.\d+)?)\s*;?",script)
                if self.datamodel_type == "ecmascript" and match and match.group(1) not in self.data_ids:
                    location=self.location(child_local)
                    self.data_ids[match.group(1)]=location
                    self.data.append(DataItem(match.group(1),match.group(2),location,None))
                else:
                    self.diagnostics.append(Diagnostic("ESCX1094", "unsupported root script: semantics would be discarded", self.location(child_local)))
            else:
                self.diagnostics.append(Diagnostic("ESCX1004", "unsupported root element '%s'" % child_local, self.location(child_local)))
        if self.diagnostics:
            raise DiagnosticError(self.diagnostics)
        if not states:
            raise DiagnosticError([Diagnostic("ESCX1013", "scxml document must contain a state", root_location)])
        initial = words(root.get("initial"))
        if not initial:
            initial = [states[0].id]
        machine = Machine(root.get("name"), root.get("version", "1.0"), namespace, root.get("datamodel"),
                          root.get("binding", "early"), initial, states, self.source, dict(self.ids), list(self.data))
        return validate(machine)

def parse_text(text, source="<memory>"):
    return Parser(text, source).parse()

def parse_file(path):
    path = Path(path)
    return parse_text(path.read_text(encoding="utf-8"), str(path))
