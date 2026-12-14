from .diagnostics import Diagnostic, DiagnosticError

VALID_STATE_KINDS = {"state", "parallel", "final", "history"}

def walk(states):
    for state in states:
        yield state
        yield from walk(state.states)

def validate(machine):
    diagnostics = []
    all_states = list(walk(machine.states))
    ids = {state.id: state for state in all_states}
    def check_initial(targets, owner, location):
        if not targets:
            diagnostics.append(Diagnostic("ESCX1096", "initial configuration must have a target", location))
        for target in targets:
            selected=ids.get(target)
            if selected is None: continue
            # A direct history child is legal as an initial target. The
            # runtime resolves its saved configuration or default transition.
            if selected.kind=="history" and selected.parent!=owner:
                diagnostics.append(Diagnostic("ESCX1097", "history initial target must be a direct child", location))
                continue
            cursor=selected
            while cursor is not None and cursor.parent!=owner:
                cursor=ids.get(cursor.parent)
            if cursor is None:
                diagnostics.append(Diagnostic("ESCX1097", "initial target '%s' is not a descendant" % target, location))
    check_initial(machine.initial, None, all_states[0].location if all_states else None)
    for state in all_states:
        if state.initial:
            check_initial(state.initial, state.id, state.location)
        if state.kind == "history":
            if state.parent is None or len(state.transitions) != 1 or not state.transitions[0].targets:
                diagnostics.append(Diagnostic("ESCX1098", "history requires one default transition with a target", state.location))
            if state.states or state.onentry or state.onexit:
                diagnostics.append(Diagnostic("ESCX1098", "history cannot contain active state content", state.location))
        if state.kind == "parallel" and state.initial:
            diagnostics.append(Diagnostic("ESCX1099", "parallel cannot specify initial", state.location))
        for block in [state.onentry, state.onexit] + [t.executable for t in state.transitions] + ([state.initial_transition.transition.executable] if state.initial_transition else []):
            def check_nodes(nodes):
                for node in nodes:
                    if node.kind == "script":
                        diagnostics.append(Diagnostic("ESCX1094", "unsupported executable '%s': semantics would be discarded" % node.kind, node.location))
                    if node.kind == "assign" and node.attributes.get("location") in ("_sessionid", "_name", "_event", "_ioprocessors"):
                        diagnostics.append(Diagnostic("ESCX2394", "system variable '%s' is read-only" % node.attributes.get("location"), node.location))
                    check_nodes(node.children)
            check_nodes(block)
        if state.kind == "parallel" and not state.states:
            diagnostics.append(Diagnostic("ESCX1005", "parallel state must contain at least one child state", state.location))
        if state.kind == "final" and (state.states or state.transitions):
            diagnostics.append(Diagnostic("ESCX1006", "final state cannot contain child states or transitions", state.location))
        if state.kind == "history" and state.history_type not in ("shallow", "deep"):
            diagnostics.append(Diagnostic("ESCX1007", "history type must be shallow or deep", state.location))
        for target in state.initial:
            if target not in ids:
                diagnostics.append(Diagnostic("ESCX1010", "unresolved initial target '%s'" % target, state.location))
        for transition in state.transitions + ([state.initial_transition.transition] if state.initial_transition else []):
            for target in transition.targets:
                if target not in ids:
                    diagnostics.append(Diagnostic("ESCX1011", "unresolved transition target '%s'" % target, transition.location))
    for target in machine.initial:
        if target not in ids:
            diagnostics.append(Diagnostic("ESCX1012", "unresolved root initial target '%s'" % target, machine.ids.get(target, all_states[0].location if all_states else None)))
    if diagnostics:
        raise DiagnosticError(diagnostics)
    return machine
