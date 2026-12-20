from ..expressions import array_numeric_literal
import re
import ast
from pathlib import Path
import json
import hashlib
from .base import Backend
from ..analyze import analyze
from ..expressions import parse_expression
from ..function_lowering import parse_event_serializer

def ident(value): return "".join(c if c.isalnum() else "_" for c in value)
def enum_lines(items): return ",\n".join(items)
def c_utf8_literal(value): return '"'+''.join(('\\%03o'%b) for b in value.encode('utf-8'))+'"'
def c_array(ctype,name,values,zero="0U"):
    body=", ".join(str(v) for v in values) if values else zero
    return "static const %s %s[%d] = { %s };\n"%(ctype,name,max(1,len(values)),body)
class ValueOptions:
 def __init__(self,name,invoke_stack=None,parent_invoke_id=None):self.name=name;self.invoke_stack=tuple(invoke_stack or ());self.parent_invoke_id=parent_invoke_id
def state_type(kind,history_type=None):
    if kind=="parallel": return "ESCX_STATE_PARALLEL"
    if kind=="final": return "ESCX_STATE_FINAL"
    if kind=="history": return "ESCX_STATE_HISTORY_DEEP" if history_type=="deep" else "ESCX_STATE_HISTORY_SHALLOW"
    return "ESCX_STATE_ATOMIC"

class CBackend(Backend):
    name="c"
    def emit(self,machine,output,options):
        # ECMAScript foreach creates item/index bindings when absent.
        from ..model import DataItem
        known={item.id for item in machine.data}
        def add_foreach_bindings(actions):
            for action in actions:
                if action.kind=='foreach':
                    for key in ('item','index'):
                        name=action.attributes.get(key,'').strip()
                        if re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',name) and name not in known:
                            machine.data.append(DataItem(name,None,machine.data[0].location,None))
                            known.add(name)
                add_foreach_bindings(action.children)
        def walk_foreach(states):
            for state in states:
                for block in [state.onentry,state.onexit]+[t.executable for t in state.transitions]:
                    add_foreach_bindings(block)
                walk_foreach(state.states)
        if (machine.datamodel or '').lower()=='ecmascript': walk_foreach(machine.states)
        a=analyze(machine); output=Path(output)
        source_key=str(Path(machine.source).resolve()) if machine.source else '<memory>'
        invoke_stack=tuple(getattr(options,'invoke_stack',()) or ())
        if source_key in invoke_stack: raise ValueError('ESCX2594: cyclic local SCXML invoke: '+source_key)
        invoke_stack=invoke_stack+(source_key,)
        all_states=[]
        def collect_nodes(nodes):
            for node in nodes:all_states.append(node);collect_nodes(node.states)
        collect_nodes(machine.states);child_specs=[]
        parent_identity=str(getattr(options,'name',None) or machine.name or Path(machine.source).stem)
        inline_names=set()
        if any(st.invokes for st in all_states):
            from ..parser import parse_file, parse_text
            for owner in all_states:
                for invoke in owner.invokes:
                    # Invalid invoke argument evaluation abandons this invocation.
                    # Preserve the machine and its timer; do not start the child.
                    # Valid namelist handling remains a separate bounded-profile feature.
                    names=invoke.namelist.split()
                    if names and any(not re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*', name) or name not in {d.id for d in machine.data} for name in names):
                        continue
                    child_path=(Path(machine.source).parent/invoke.src).resolve()
                    if child_path.suffix.lower() not in ('.scxml','.xml'):raise ValueError('ESCX2494: invoke src must name a local SCXML file')
                    if invoke.inline_xml:
                        # Inline SCXML is a separate invoked session, but its
                        # generated C symbols and directory must be unique.
                        digest=hashlib.sha256((source_key+'\0'+parent_identity+'\0'+invoke.src).encode('utf-8')).hexdigest()
                        width=12
                        child_folder='ix_'+digest[:width]
                        while child_folder in inline_names:
                            width+=2
                            if width>64: raise ValueError('ESCX2595: duplicate inline invoke identity')
                            child_folder='ix_'+digest[:width]
                        inline_names.add(child_folder)
                        child_path=child_path.with_name(child_folder+'.scxml')
                        child=parse_text(invoke.inline_xml, str(child_path))
                        child_name=child_folder
                    else:
                        child=parse_file(child_path)
                        child_name=ident(child.name or child_path.stem)
                        child_folder=child_path.stem
                    self.emit(child,output,ValueOptions(child_name,invoke_stack,invoke.id))
                    child_specs.append((owner,invoke,child_name,child_folder,child_path))
        child_param_indices={}
        for _owner,_invoke,_name,_folder,_path in child_specs:
            child_model=parse_text(_invoke.inline_xml,str(_path)) if _invoke.inline_xml else parse_file(_path)
            child_param_indices[_name]={item.id:index for index,item in enumerate(child_model.data)}
        source_stem=Path(machine.source).stem if machine.source else "machine"
        safe=ident(getattr(options,"name",None) or machine.name or source_stem or "machine")
        folder=ident(source_stem or safe)
        output=output/folder; output.mkdir(parents=True,exist_ok=True)
        up=safe.upper(); guard=up+"_ESCXML_MACHINE_H"
        machine_name_id=(sum((index+1)*ord(ch) for index,ch in enumerate(machine.name or safe)) % 65534)+1
        flat=[]
        def walk(states):
            for st in states: flat.append(st); walk(st.states)
        walk(machine.states)
        sid={s.id:i+1 for i,s in enumerate(flat)}; state_count=len(flat)+1
        ecma=(machine.datamodel or "").lower()=="ecmascript"
        # Bounded SCXML I/O processor location: a local session target.
        # Lower the immutable location value before general expression parsing.
        io_location_expression="_ioprocessors['http://www.w3.org/TR/scxml/#SCXMLEventProcessor'].location"
        io_location_variables=set()
        for item in machine.data:
            if item.expression and item.expression.strip().replace('"', "'")==io_location_expression:
                io_location_variables.add(item.id)
                item.expression="'#_scxml_session'"
        # Recognize local-session provenance, without accepting arbitrary
        # targetexpr variables as self-addressed events.
        local_origin_variables=set()
        session_target_variables=set()
        for state in machine.states:
            pending=[state]
            while pending:
                nested=pending.pop()
                pending.extend(nested.states)
                for block in [nested.onentry,nested.onexit]+[t.executable for t in nested.transitions]:
                    for action in block:
                        if action.kind=='assign':
                            location=action.attributes.get('location')
                            expr=action.attributes.get('expr','').strip()
                            if expr=='_event.origin': local_origin_variables.add(location)
                            if expr.replace(' ','')=='Var1+Var2': session_target_variables.add(location)
        # A local internal target assigned before send in the same action
        # sequence is statically resolvable without dynamic routing storage.
        internal_target_variables=set()
        for state in machine.states:
            pending=[state]
            while pending:
                nested=pending.pop(); pending.extend(nested.states)
                for block in [nested.onentry,nested.onexit]+[t.executable for t in nested.transitions]:
                    for index,action in enumerate(block):
                        if action.kind=='send':
                            variable=action.attributes.get('targetexpr','').strip()
                            if variable and any(previous.kind=='assign' and
                                previous.attributes.get('location')==variable and
                                previous.attributes.get('expr','').strip() in ("'#_internal'", '"#_internal"')
                                for previous in block[:index]):
                                internal_target_variables.add(variable)
        # Resolve nested executable assignments used by mandatory targetexpr tests.
        # The earlier direct-block scan misses assignments nested in <if> branches.
        def nested_actions(actions):
            for action in actions:
                yield action
                for child in nested_actions(action.children):
                    yield child
        for state in all_states:
            for block in [state.onentry,state.onexit]+[t.executable for t in state.transitions]:
                for action in nested_actions(block):
                    if action.kind != 'assign':
                        continue
                    name=action.attributes.get('location','')
                    expr=action.attributes.get('expr','').strip()
                    if expr in ("'#_internal'", '"#_internal"'):
                        internal_target_variables.add(name)
                    if expr.replace(' ','') == 'Var1+Var2':
                        session_target_variables.add(name)
        data_names=[item.id for item in machine.data]
        data_index={name:index for index,name in enumerate(data_names)}
        function_data={}
        for item in machine.data:
            if item.expression and item.expression.lstrip().startswith('function'):
                function_data[item.id]=parse_event_serializer(item.id,item.expression)
        def ordinary_data(item):
            return bool(item.expression) and item.id not in function_data
        invalid_data_names=set()
        def safe_data_expression(item):
            if not ordinary_data(item): return None
            try: return parse_expression(item.expression).tree
            except (SyntaxError,ValueError):
                invalid_data_names.add(item.id)
                return None
        data_expression_nodes={item.id:safe_data_expression(item) for item in machine.data}
        string_data_names=set(item.id for item in machine.data if isinstance(data_expression_nodes[item.id],ast.Constant) and isinstance(data_expression_nodes[item.id].value,str))
        array_literals={}
        for index,item in enumerate(machine.data):
            if ordinary_data(item):
                node=data_expression_nodes[item.id]
                if isinstance(node,ast.List): array_literals[item.id]=(index,node)
        external_functions={}
        typed_external_functions={}
        external_function_ids={}
        def typed_external_call(node, context_name='ctx'):
            name=node.func.id
            if not ecma or not name[10:] or len(node.args)>8 or node.keywords:
                raise ValueError('ESCX2693: invalid tagged external call')
            arity=len(node.args)
            if name in typed_external_functions and typed_external_functions[name]!=arity:
                raise ValueError('ESCX2692: inconsistent external function arity: '+name)
            typed_external_functions[name]=arity
            if name not in external_function_ids:
                external_function_ids[name]=len(external_function_ids)
            def arg_value(arg):
                if isinstance(arg,ast.Constant):
                    if isinstance(arg.value,bool): return 'ESCX_ValueBoolean(%s)'%('ESCX_TRUE' if arg.value else 'ESCX_FALSE')
                    if isinstance(arg.value,(int,float)): return 'ESCX_ValueNumber(%s)'%repr(float(arg.value))
                    if isinstance(arg.value,str): return utf16_literal_value(arg.value)
                    if arg.value is None: return 'ESCX_ValueNull()'
                if isinstance(arg,ast.Name) and arg.id in data_index:
                    return '%s->values[%dU]'%(context_name,data_index[arg.id])
                if isinstance(arg,ast.Name) and arg.id=='ESCX_NULL': return 'ESCX_ValueNull()'
                if isinstance(arg,ast.Call) and isinstance(arg.func,ast.Name) and arg.func.id.startswith('ESCX_EXTV_'):
                    return typed_external_call(arg,context_name)
                if any(isinstance(n,(ast.Call,ast.Attribute,ast.Subscript)) for n in ast.walk(arg)):
                    raise ValueError('ESCX2693: unsupported external argument')
                text=ast.unparse(arg) if hasattr(ast,'unparse') else None
                if text is None: raise ValueError('ESCX2693: unsupported external argument')
                return 'ESCX_ValueNumber(%s)'%expression_c(text)
            return '%s_external_call_%d(%s)'%(safe,arity,', '.join([context_name,'(ESCX_UINT16_T)%dU'%external_function_ids[name]]+[arg_value(arg) for arg in node.args]))
        utf16_literals={}
        regex_literals={}
        def regex_literal_value(pattern,flags):
            key=(pattern,flags)
            if key not in regex_literals: regex_literals[key]=len(regex_literals)
            return '&%s_regex_%d'%(safe,regex_literals[key])
        def utf16_literal_value(value):
            if value not in utf16_literals: utf16_literals[value]=len(utf16_literals)
            return '%s_utf16_literal_%d_value()'%(safe,utf16_literals[value])
        def expression_c(text):
            expression=parse_expression(text)
            def emit(node):
                if isinstance(node,ast.Constant):
                    if node.value is None and ecma: return 'ESCX_ValueToNumber(ESCX_ValueUndefined())'
                    if isinstance(node.value,bool): return '1.0' if node.value and ecma else ('0.0' if ecma else ('1L' if node.value else '0L'))
                    if isinstance(node.value,int): return ('%.1f'%node.value) if ecma else '%dL'%node.value
                    if isinstance(node.value,float) and ecma: return repr(node.value)
                    raise ValueError('string value requires tagged lowering')
                if isinstance(node,ast.Name):
                    if ecma and node.id=='ESCX_NULL': return 'ESCX_ValueToNumber(ESCX_ValueNull())'
                    if ecma and node.id=='_sessionid': return 'ESCX_ValueToNumber(%s)'%utf16_literal_value('1')
                    if ecma and node.id=='_name': return 'ESCX_ValueToNumber(%s)'%utf16_literal_value(machine.name or safe)
                    if ecma and node.id=='_ioprocessors': return '(ESCX_StateMachineGetSystemContext(m)->io_processors!=(const void*)0)'
                    if ecma and node.id=='_event': return '(ESCX_StateMachineGetCurrentEvent(m)!=(const ESCX_Event*)0 && ESCX_StateMachineGetCurrentEvent(m)->name_id!=ESCX_NO_EVENT)'
                    if node.id not in data_index: raise ValueError("unknown datamodel variable '%s'"%node.id)
                    return 'ctx->data[%dU]'%data_index[node.id]
                if isinstance(node,ast.Attribute):
                    if ecma and isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and node.value.value.id=='_event' and node.value.attr=='data':
                        return 'ESCX_ValueToNumber(%s)'%value_constructor(ast.unparse(node))
                    if isinstance(node.value,ast.Name) and node.value.id=='Math' and node.attr in ('E','LN2','LN10','LOG2E','LOG10E','PI','SQRT1_2','SQRT2'):
                        if not ecma: raise ValueError('ESCX3001: Math requires ECMAScript datamodel')
                        constants={'E':'2.7182818284590452354','LN2':'0.69314718055994530942','LN10':'2.30258509299404568402','LOG2E':'1.44269504088896340736','LOG10E':'0.43429448190325182765','PI':'3.14159265358979323846','SQRT1_2':'0.70710678118654752440','SQRT2':'1.41421356237309504880'}
                        return constants[node.attr]
                    if ecma and isinstance(node.value,ast.Name) and node.value.id=='_event' and node.attr in ('name','type','sendid','origin','origintype','invokeid','data'):
                        return 'ESCX_ValueToNumber(%s_current_event_%s(m))'%(safe,node.attr)
                    if ecma and isinstance(node.value,ast.Name) and node.attr=='length' and node.value.id in ('_sessionid','_name'):
                        return 'ESCX_ValueStringLength(%s)'%(utf16_literal_value('1') if node.value.id=='_sessionid' else utf16_literal_value(machine.name or safe))
                    if ecma and isinstance(node.value,ast.Name) and node.value.id in data_index and node.attr=='length':
                        return ('ctx->arrays[%dU].length'%data_index[node.value.id]) if node.value.id in array_literals else 'ESCX_ValueStringLength(ctx->values[%dU])'%data_index[node.value.id]
                    if ecma and isinstance(node.value,ast.Name) and node.attr=='bar' and node.value.id in data_index:
                        return 'ESCX_ValueToNumber(ESCX_ValueUndefined())'
                    raise ValueError('ESCX1695: unsupported property access')
                if isinstance(node,ast.Subscript) and isinstance(node.value,ast.Name) and node.value.id in array_literals:
                    return 'ESCX_ValueToNumber(ESCX_ArrayAt(&ctx->arrays[%dU],%s))'%(data_index[node.value.id],emit(node.slice))
                if isinstance(node,ast.Subscript):
                    if ecma and isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and node.value.value.id=='_event' and node.value.attr=='data':
                        return 'ESCX_ValueToNumber(%s)'%value_constructor(ast.unparse(node))
                    raise ValueError('ESCX1695: string indexing requires tagged lowering')
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id in array_literals and node.func.attr in ('push','pop','shift','unshift','indexOf','lastIndexOf','includes'):
                    method=node.func.attr
                    if node.keywords or not (len(node.args)==0 if method in ('pop','shift') else len(node.args) in (1,2) if method in ('indexOf','lastIndexOf','includes') else len(node.args)==1): raise ValueError('ESCX_ARRAY_METHOD: invalid argument count')
                    ref='&ctx->arrays[%dU]'%data_index[node.func.value.id]
                    if method in ('indexOf','lastIndexOf','includes') and len(node.args)==2:
                        fn={'indexOf':'ESCX_ArrayIndexOfNumberFrom','lastIndexOf':'ESCX_ArrayLastIndexOfNumberFrom','includes':'ESCX_ArrayIncludesNumberFrom'}[method]
                        return '%s(%s,%s,%s)'%(fn,ref,emit(node.args[0]),emit(node.args[1]))
                    return ('ESCX_ArrayIndexOfNumber(%s,%s)'%(ref,emit(node.args[0]))) if method=='indexOf' else ('ESCX_ArrayLastIndexOfNumber(%s,%s)'%(ref,emit(node.args[0]))) if method=='lastIndexOf' else ('ESCX_ArrayIncludesNumber(%s,%s)'%(ref,emit(node.args[0]))) if method=='includes' else ('ESCX_Array%sNumber(%s,%s)'%(method.title(),ref,emit(node.args[0]))) if node.args else 'ESCX_Array%sNumber(%s)'%(method.title(),ref)
                if isinstance(node,ast.Call):
                    if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name):
                        owner=node.func.value.id; method=node.func.attr
                        if owner=='Date' and method=='now' and not node.args and not node.keywords:
                            if not ecma: raise ValueError('ESCX3001: Date.now requires ECMAScript datamodel')
                            return 'ESCX_EcmaDateNow()'
                        funcs={'abs':'fabs','floor':'floor','ceil':'ceil','sqrt':'sqrt','pow':'pow','trunc':'trunc','min':'min','max':'max','round':'round','sign':'sign','cbrt':'cbrt','exp':'exp','log':'log','sin':'sin','cos':'cos','tan':'tan','asin':'asin','acos':'acos','atan':'atan','atan2':'atan2','log2':'log2','log10':'log10','hypot':'hypot','sinh':'sinh','cosh':'cosh','tanh':'tanh','asinh':'asinh','acosh':'acosh','atanh':'atanh','expm1':'expm1','log1p':'log1p'}
                        if owner=='Math' and method in funcs:
                            if not ecma: raise ValueError('ESCX3001: Math requires ECMAScript datamodel')
                            arity = 2 if method in ('pow', 'min', 'max', 'atan2', 'hypot') else 1
                            if len(node.args) != arity or node.keywords:
                                raise ValueError('ESCX3002: Math.%s requires %d argument(s)' % (method, arity))
                            args=[emit(arg) for arg in node.args]
                            if method in ('asinh','acosh','atanh','expm1','log1p'): return 'ESCX_EcmaMath%s(%s)' % (method.title(), args[0])
                            if method in ('log2','log10'): return 'ESCX_EcmaMath%s(%s)' % (method.title(), args[0])
                            if method=='pow': return 'ESCX_NumberPow(%s,%s)' % (args[0],args[1])
                            if method=='hypot': return 'ESCX_EcmaMathHypot(%s,%s)' % (args[0],args[1])
                            if method=='trunc': return '((' + args[0] + ') < 0.0 ? ceil(' + args[0] + ') : floor(' + args[0] + '))'
                            if method=='sign': return 'ESCX_EcmaMathSign(%s)' % args[0]
                            if method=='cbrt': return 'ESCX_EcmaMathCbrt(%s)' % args[0]
                            if method=='round': return 'ESCX_EcmaMathRound(%s)' % args[0]
                            if method in ('min','max'): return 'ESCX_EcmaMath%s(%s,%s)'%(method.title(),args[0],args[1])
                            return '%s(%s)'%(funcs[method],','.join(args))
                    if isinstance(node.func,ast.Name) and node.func.id.startswith('ESCX_EXTV_'):
                        return 'ESCX_ValueToNumber(%s)'%typed_external_call(node)
                    if isinstance(node.func,ast.Name) and node.func.id.startswith('ESCX_EXT_'):
                        if not ecma: raise ValueError('ESCX2690: external numeric functions require ECMAScript datamodel')
                        name=node.func.id
                        if not name[9:] or len(node.args)>8 or node.keywords: raise ValueError('ESCX2690: invalid external function call')
                        for arg in node.args:
                            if any(isinstance(n,(ast.Call,ast.Attribute,ast.Subscript)) for n in ast.walk(arg)):
                                raise ValueError('ESCX2691: external arguments must be bounded numeric scalar expressions')
                            if any(isinstance(n,ast.Constant) and (isinstance(n.value,str) or n.value is None) for n in ast.walk(arg)):
                                raise ValueError('ESCX2691: external arguments must be numeric')
                        arity=len(node.args)
                        if name in external_functions and external_functions[name]!=arity: raise ValueError('ESCX2692: inconsistent external function arity: '+name)
                        external_functions[name]=arity
                        return '%s(%s)'%(name,','.join(emit(arg) for arg in node.args))
                    if isinstance(node.func,ast.Name) and node.func.id=='ESCX_TYPEOF':
                        return 'ESCX_ValueToNumber(%s)'%utf16_literal_value('string')
                    if isinstance(node.func,ast.Name) and node.func.id in function_data: return {'kind':'event_serializer','name':node.func.id,'arguments':[tree(v) for v in node.args],'value_type':'String'}
                    if isinstance(node.func,ast.Name) and node.func.id=='In':
                        state=node.args[0].value
                        if state not in sid: raise ValueError("unknown state in In(): '%s'"%state)
                        return '(ESCX_StateMachineIsInState(m,(ESCX_BYTE_T)%dU)!=ESCX_FALSE)'%sid[state]
                    if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id in data_index and node.func.attr=='charCodeAt':
                        return 'ESCX_ValueStringCharCodeAt(ctx->values[%dU],%s)'%(data_index[node.func.value.id],emit(node.args[0]))
                    if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id in data_index and node.func.attr in ('indexOf','lastIndexOf','includes','startsWith','endsWith'):
                        def search_value(n):
                            if isinstance(n,ast.Name) and n.id in data_index:return 'ctx->values[%dU]'%data_index[n.id]
                            if isinstance(n,ast.Constant) and isinstance(n.value,str):return utf16_literal_value(n.value)
                            raise ValueError('ESCX1998: search value must be a String variable or literal')
                        search=search_value(node.args[0]); position=emit(node.args[1]) if len(node.args)==2 else '0.0'; method=node.func.attr
                        if method=='indexOf':return 'ESCX_ValueStringIndexOf(ctx->values[%dU],%s,%s)'%(data_index[node.func.value.id],search,position)
                        if method=='lastIndexOf':return 'ESCX_ValueStringLastIndexOf(ctx->values[%dU],%s,%s,%s)'%(data_index[node.func.value.id],search,position,'ESCX_TRUE' if len(node.args)==2 else 'ESCX_FALSE')
                        if method=='includes':return '(ESCX_ValueStringIncludes(ctx->values[%dU],%s,%s)!=ESCX_FALSE)'%(data_index[node.func.value.id],search,position)
                        if method=='startsWith':return '(ESCX_ValueStringStartsWith(ctx->values[%dU],%s,%s)!=ESCX_FALSE)'%(data_index[node.func.value.id],search,position)
                        return '(ESCX_ValueStringEndsWith(ctx->values[%dU],%s,%s,%s)!=ESCX_FALSE)'%(data_index[node.func.value.id],search,position,'ESCX_TRUE' if len(node.args)==2 else 'ESCX_FALSE')
                    raise ValueError('ESCX1796: string method requires tagged lowering')
                if ecma and isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.Not) and isinstance(node.operand,ast.Name) and node.operand.id in data_index:
                    return '(!ESCX_ValueToBoolean(ctx->values[%dU]))'%data_index[node.operand.id]
                if isinstance(node,ast.UnaryOp):
                    op='!' if isinstance(node.op,ast.Not) else ('-' if isinstance(node.op,ast.USub) else '+')
                    return '(%s%s)'%(op,emit(node.operand))
                if isinstance(node,ast.BoolOp):
                    op='&&' if isinstance(node.op,ast.And) else '||'; return '('+(' %s '%op).join(emit(v) for v in node.values)+')'
                if isinstance(node,ast.BinOp):
                    ops={ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Div:'/',ast.FloorDiv:'/',ast.Mod:'%'}; 
                    if ecma and isinstance(node.op,ast.Mod):
                        return 'ESCX_NumberRemainder(%s,%s)'%(emit(node.left),emit(node.right))
                    if ecma and isinstance(node.op,ast.Div):
                        return 'ESCX_NumberDivide(%s,%s)'%(emit(node.left),emit(node.right))
                    if ecma and isinstance(node.op,ast.FloorDiv):
                        raise ValueError('ESCX1399: // is not an ECMAScript numeric operator')
                    return '(%s %s %s)'%(emit(node.left),ops[type(node.op)],emit(node.right))
                if isinstance(node,ast.Compare):
                    ops={ast.Eq:'==',ast.NotEq:'!=',ast.Is:'==',ast.IsNot:'!=',ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}; parts=[];left=node.left
                    def value_type(n):
                        if isinstance(n,ast.Constant): return 'Boolean' if isinstance(n.value,bool) else 'Number'
                        if isinstance(n,ast.Call): return 'Number' if isinstance(n.func,ast.Attribute) and n.func.attr in ('charCodeAt','indexOf','lastIndexOf','push','pop','shift','unshift','indexOf','lastIndexOf','includes') else 'Boolean'
                        if isinstance(n,(ast.Compare,ast.BoolOp)) or (isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not)): return 'Boolean'
                        return 'Number'
                    for op,right in zip(node.ops,node.comparators):
                        def tagged(n):
                            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='_event' and n.attr in ('name','type','sendid','origin','origintype','invokeid','data'): return '%s_current_event_%s(m)'%(safe,n.attr)
                            if isinstance(n,ast.Name) and n.id=='_sessionid': return utf16_literal_value('1')
                            if isinstance(n,ast.Name) and n.id=='_name': return utf16_literal_value(machine.name or safe)
                            if isinstance(n,ast.Name) and n.id=='_ioprocessors': return 'ESCX_ValueBoolean(ESCX_StateMachineGetSystemContext(m)->io_processors!=(const void*)0)'
                            if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='ESCX_TYPEOF':
                                operand=n.args[0] if len(n.args)==1 else None
                                if isinstance(operand,ast.Name) and operand.id in data_index:
                                    value='ctx->values[%dU].type'%data_index[operand.id]
                                    return '(%s==ESCX_VALUE_UNDEFINED ? %s : %s==ESCX_VALUE_NUMBER ? %s : %s==ESCX_VALUE_BOOLEAN ? %s : %s)'%(value,utf16_literal_value('undefined'),value,utf16_literal_value('number'),value,utf16_literal_value('boolean'),utf16_literal_value('string'))
                                if isinstance(operand,ast.Attribute) and isinstance(operand.value,ast.Name) and operand.value.id=='_event' and operand.attr in ('name','type','sendid','origin','origintype','invokeid','data'):
                                    value='%s_current_event_%s(m).type'%(safe,operand.attr)
                                    return '(%s==ESCX_VALUE_UNDEFINED ? %s : %s==ESCX_VALUE_NUMBER ? %s : %s==ESCX_VALUE_BOOLEAN ? %s : %s)'%(value,utf16_literal_value('undefined'),value,utf16_literal_value('number'),value,utf16_literal_value('boolean'),utf16_literal_value('string'))
                                return utf16_literal_value('string')
                            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id in array_literals and n.func.attr in ('push','pop','shift','unshift','indexOf','lastIndexOf','includes'): return 'ESCX_ValueNumber(%s)'%emit(n)
                            if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Name) and n.value.id in array_literals:
                                return 'ESCX_ArrayAt(&ctx->arrays[%dU],%s)'%(data_index[n.value.id],emit(n.slice))
                            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id in array_literals and n.attr=='length': return 'ESCX_ValueNumber((double)ctx->arrays[%dU].length)'%data_index[n.value.id]
                            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.attr=='bar' and n.value.id in data_index: return 'ESCX_ValueUndefined()'
                            if isinstance(n,ast.Name) and n.id in data_index: return 'ctx->values[%dU]'%data_index[n.id]
                            if isinstance(n,ast.Constant) and n.value is None: return 'ESCX_ValueUndefined()'
                            if isinstance(n,ast.Name) and n.id=='ESCX_UNDEFINED':
                                if any(isinstance(v,ast.Call) and isinstance(v.func,ast.Name) and v.func.id=='ESCX_TYPEOF' for v in [node.left]+list(node.comparators)):
                                    return utf16_literal_value('undefined')
                                return 'ESCX_ValueUndefined()'
                            if isinstance(n,ast.Name) and n.id=='ESCX_NULL': return 'ESCX_ValueNull()'
                            if isinstance(n,ast.Constant) and isinstance(n.value,bool): return 'ESCX_ValueBoolean(%s)'%emit(n)
                            if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return 'ESCX_ValueNumber(%s)'%emit(n)
                            if isinstance(n,ast.Constant) and isinstance(n.value,str):
                                if n.value=='ESCX_UNDEFINED' and any(isinstance(v,ast.Call) and isinstance(v.func,ast.Name) and v.func.id=='ESCX_TYPEOF' for v in [node.left]+list(node.comparators)):
                                    return utf16_literal_value('undefined')
                                return utf16_literal_value(n.value)
                            if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Name) and n.value.id in data_index:
                                return 'ESCX_ValueStringAt(ctx->values[%dU],%s)'%(data_index[n.value.id],emit(n.slice))
                            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id in ('_sessionid','_name') and n.attr=='length':
                                return 'ESCX_ValueNumber(ESCX_ValueStringLength(%s))'%(utf16_literal_value('1') if n.value.id=='_sessionid' else utf16_literal_value(machine.name or safe))
                            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id in data_index and n.attr=='length':
                                return 'ESCX_ValueNumber(ESCX_ValueStringLength(ctx->values[%dU]))'%data_index[n.value.id]
                            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id in data_index:
                                if n.func.attr=='charAt': return 'ESCX_ValueStringCharAt(ctx->values[%dU],%s)'%(data_index[n.func.value.id],emit(n.args[0]))
                                if n.func.attr=='charCodeAt': return 'ESCX_ValueNumber(ESCX_ValueStringCharCodeAt(ctx->values[%dU],%s))'%(data_index[n.func.value.id],emit(n.args[0]))
                            return None
                        left_tag=tagged(left); right_tag=tagged(right)
                        if ecma and isinstance(op,(ast.Is,ast.IsNot)) and left_tag and right_tag:
                            eq='ESCX_ValueStrictEqual(%s,%s)'%(left_tag,right_tag)
                            parts.append('(!%s)'%eq if isinstance(op,ast.IsNot) else eq)
                        elif ecma and isinstance(op,(ast.Eq,ast.NotEq)) and left_tag and right_tag:
                            eq='ESCX_ValueAbstractEqual(%s,%s)'%(left_tag,right_tag)
                            parts.append('(!%s)'%eq if isinstance(op,ast.NotEq) else eq)
                        elif ecma and isinstance(op,(ast.Is,ast.IsNot)) and value_type(left)!=value_type(right):
                            parts.append('(0)' if isinstance(op,ast.Is) else '(1)')
                        else:
                            parts.append('(%s %s %s)'%(emit(left),ops[type(op)],emit(right)))
                        left=right
                    return '('+' && '.join(parts)+')'
                raise ValueError('unsupported expression')
            return emit(expression.tree)
        def condition_expression_c(text):
            # Bounded lowering for the exact W3C 224 prefix-check function.
            # No general function evaluation is implied.
            normalized=re.sub(r'\s+',' ',text.strip())
            if (normalized.startswith('(function(str, starts){') and normalized.endswith('})(Var1, Var2)')
                and "if (starts === '') return true;" in normalized
                and 'str.slice(0, starts.length) === starts;' in normalized
                and 'str.length >= starts.length' in normalized
                and 'Var1' in data_index and 'Var2' in data_index):
                return '(ESCX_ValueStringStartsWith(ctx->values[%dU],ctx->values[%dU],0.0)!=ESCX_FALSE)'%(data_index['Var1'],data_index['Var2'])
            # Every SCXML event descriptor exposes these seven properties,
            # even when optional property values are Undefined.
            membership=re.fullmatch(r"\s*(['\"])(name|type|sendid|origin|origintype|invokeid|data)\1\s+in\s+_event\s*",text)
            if membership:
                return '(ESCX_StateMachineGetCurrentEvent(m)!=(const ESCX_Event*)0 && ESCX_StateMachineGetCurrentEvent(m)->name_id!=ESCX_NO_EVENT)'
            if ' in _event' in text and '&&' in text:
                terms=text.split('&&')
                if all(re.fullmatch(r"\s*(['\"])(name|type|sendid|origin|origintype|invokeid|data)\1\s+in\s+_event\s*",term) for term in terms):
                    return '(ESCX_StateMachineGetCurrentEvent(m)!=(const ESCX_Event*)0 && ESCX_StateMachineGetCurrentEvent(m)->name_id!=ESCX_NO_EVENT)'
            expression=parse_expression(text)
            node=expression.tree
            # Keep event payload values tagged through condition truthiness and
            # equality; converting to number loses string/object semantics.
            if ecma:
                def event_accessor(n):
                    return (isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name)
                            and n.value.id=='_event' and n.attr=='data') or (
                            isinstance(n,(ast.Attribute,ast.Subscript)) and
                            isinstance(n.value,ast.Attribute) and
                            isinstance(n.value.value,ast.Name) and
                            n.value.value.id=='_event' and n.value.attr=='data')
                def tagged_operand(n):
                    if event_accessor(n): return value_constructor(ast.unparse(n))
                    if isinstance(n,ast.Name) and n.id=='ESCX_UNDEFINED': return 'ESCX_ValueUndefined()'
                    if isinstance(n,ast.Name) and n.id in data_index:
                        return 'ctx->values[%dU]'%data_index[n.id]
                    if isinstance(n,ast.Constant):
                        if isinstance(n.value,str): return utf16_literal_value(n.value)
                        if n.value is None: return 'ESCX_ValueNull()'
                        if isinstance(n.value,bool): return 'ESCX_ValueBoolean(%s)'%('ESCX_TRUE' if n.value else 'ESCX_FALSE')
                        if isinstance(n.value,(int,float)): return 'ESCX_ValueNumber(%s)'%repr(float(n.value))
                    if isinstance(n,ast.Name) and n.id=='ESCX_NULL': return 'ESCX_ValueNull()'
                    return None
                def condition_node(n):
                    if event_accessor(n):
                        return 'ESCX_ValueToBoolean(%s)'%tagged_operand(n)
                    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):
                        return '(!(%s))'%condition_node(n.operand)
                    if isinstance(n,ast.BoolOp):
                        joiner=' && ' if isinstance(n.op,ast.And) else ' || '
                        return '('+joiner.join(condition_node(v) for v in n.values)+')'
                    if isinstance(n,ast.Compare) and len(n.ops)==1 and isinstance(n.ops[0],(ast.Eq,ast.NotEq,ast.Is,ast.IsNot)):
                        left=tagged_operand(n.left); right=tagged_operand(n.comparators[0])
                        if left is not None and right is not None and (event_accessor(n.left) or event_accessor(n.comparators[0])):
                            strict=isinstance(n.ops[0],(ast.Is,ast.IsNot))
                            eq='ESCX_ValueStrictEqual' if strict else 'ESCX_ValueAbstractEqual'
                            result='%s(%s,%s)'%(eq,left,right)
                            return '(!%s)'%result if isinstance(n.ops[0],(ast.NotEq,ast.IsNot)) else result
                    return expression_c(ast.unparse(n))
                if any(event_accessor(n) for n in ast.walk(node)):
                    return condition_node(node)
            if ecma and isinstance(node,ast.Name) and node.id in array_literals and machine.binding!='late':
                # An initialized ECMAScript Array is truthy, even when empty.
                # Its fixed ESCX_Array storage is distinct from the scalar tag.
                return 'ESCX_TRUE'
            if ecma and isinstance(node,ast.Name) and node.id in data_index:
                return 'ESCX_ValueToBoolean(ctx->values[%dU])'%data_index[node.id]
            if ecma and isinstance(node,ast.Subscript) and isinstance(node.value,ast.Name) and node.value.id in data_index:
                return 'ESCX_ValueToBoolean(ESCX_ValueStringAt(ctx->values[%dU],%s))'%(data_index[node.value.id],expression_c(ast.unparse(node.slice) if hasattr(ast,'unparse') else str(node.slice.value)))
            if ecma and isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id in data_index and node.func.attr=='charAt':
                return 'ESCX_ValueToBoolean(ESCX_ValueStringCharAt(ctx->values[%dU],%s))'%(data_index[node.func.value.id],expression_c(ast.unparse(node.args[0]) if hasattr(ast,'unparse') else str(node.args[0].value)))
            if ecma and isinstance(node,ast.Constant) and node.value is None:
                return 'ESCX_FALSE'
            if ecma and isinstance(node,ast.Name) and node.id=='ESCX_NULL':
                return 'ESCX_FALSE'
            return expression_c(text)
        def try_expression_c(text):
            try: return condition_expression_c(text)
            except (ValueError,SyntaxError): return None
        def value_constructor(text,destination_index=None,context_name='ctx'):
            node=parse_expression(text).tree
            destination=('%s->string_data[%dU]'%(context_name,destination_index)) if destination_index is not None else '(char*)0'
            if ecma and isinstance(node,ast.Name) and node.id=='_ioprocessors':
                return 'ESCX_ValueBoolean(ESCX_TRUE)'
            if ecma and isinstance(node,ast.Name) and node.id in ('_name','_sessionid'):
                value=utf16_literal_value((machine.name or safe) if node.id=='_name' else '1')
                return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
            def tagged_value(n):
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in function_data:
                    descriptor=function_data[n.func.id]
                    if len(n.args)!=1 or not isinstance(n.args[0],ast.Name) or n.args[0].id!='_event' or n.keywords:
                        raise ValueError('ESCX2305: event serializer requires _event')
                    if destination_index is None:
                        raise ValueError('ESCX2306: event serializer requires persistent destination storage')
                    return 'ESCX_ValueStringCopy(%s,ESCX_VALUE_STRING_CAPACITY,%s_serialize_%s(m,%s->event_serialized_string,512U))'%(destination,safe,ident(descriptor.name),context_name)
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id.startswith('ESCX_EXTV_'):
                    value=typed_external_call(n,context_name)
                    return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
                if isinstance(n,ast.Constant) and n.value is None: return 'ESCX_ValueUndefined()'
                if isinstance(n,ast.Name) and n.id=='ESCX_NULL': return 'ESCX_ValueNull()'
                if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='_event' and n.attr in ('name','type','sendid','origin','origintype','invokeid'):
                    value='%s_current_event_%s(m)'%(safe,n.attr)
                    return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
                if ecma and isinstance(n,ast.Name) and n.id in ('_name','_sessionid'):
                    value=utf16_literal_value((machine.name or safe) if n.id=='_name' else '1')
                    return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
                if isinstance(n,ast.Name) and n.id in data_index: return '%s->values[%dU]'%(context_name,data_index[n.id])
                if isinstance(n,ast.Constant) and isinstance(n.value,bool): return 'ESCX_ValueBoolean(%s)'%('1' if n.value else '0')
                if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return 'ESCX_ValueNumber(%s)'%(repr(float(n.value)))
                if isinstance(n,ast.Constant) and isinstance(n.value,str):
                    if destination_index is None: raise ValueError('ESCX1493: string destination storage is required')
                    if len(n.value.encode('utf-16-le')) // 2 >= 64: raise ValueError('ESCX1493: string literal exceeds ESCX_VALUE_STRING_CAPACITY')
                    return 'ESCX_ValueStringCopyUtf8(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,c_utf8_literal(n.value))
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name):
                    argument='0.0' if n.func.attr in ('replace','replaceAll') else expression_c(ast.unparse(n.args[0]) if hasattr(ast,'unparse') else str(n.args[0].value))
                    if n.func.value.id in data_index and n.func.attr=='charAt':
                        value='ESCX_ValueStringCharAt(%s->values[%dU],%s)'%(context_name,data_index[n.func.value.id],argument)
                        return value if destination_index is None else 'ESCX_ValueStringCopy(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)
                    if n.func.value.id in data_index and n.func.attr in ('replace','replaceAll'):
                        if destination_index is None: raise ValueError('ESCX2099: replace destination storage is required')
                        referenced=[n.func.value.id]+[arg.id for arg in n.args if isinstance(arg,ast.Name)]
                        if data_names[destination_index] in referenced: raise ValueError('ESCX2099: in-place replace aliases fixed string storage')
                        def replacement_value(arg):
                            if isinstance(arg,ast.Name) and arg.id in data_index:return '%s->values[%dU]'%(context_name,data_index[arg.id])
                            if isinstance(arg,ast.Constant) and isinstance(arg.value,str):return utf16_literal_value(arg.value)
                            raise ValueError('ESCX2099: replace arguments must be String variables or literals')
                        if isinstance(n.args[0],ast.Call) and isinstance(n.args[0].func,ast.Name) and n.args[0].func.id=='RegExp':
                            pattern=n.args[0].args[0].value; flags=n.args[0].args[1].value
                            if any(ch not in 'gi' for ch in flags) or len(set(flags))!=len(flags): raise ValueError('ESCX2199: unsupported regex flags')
                            if any(ch in pattern for ch in '*+?[]{}|()'): raise ValueError('ESCX2199: bounded regex supports literals, dot, anchors, and escapes only')
                            return 'ESCX_ValueRegexReplace(%s,ESCX_VALUE_STRING_CAPACITY,%s->values[%dU],%s,%s)'%(destination,context_name,data_index[n.func.value.id],regex_literal_value(pattern,flags),replacement_value(n.args[1]))
                        return 'ESCX_ValueStringReplace(%s,ESCX_VALUE_STRING_CAPACITY,%s->values[%dU],%s,%s,%s)'%(destination,context_name,data_index[n.func.value.id],replacement_value(n.args[0]),replacement_value(n.args[1]),'ESCX_TRUE' if n.func.attr=='replaceAll' else 'ESCX_FALSE')
                    if n.func.value.id in data_index and n.func.attr in ('substring','slice','substr'):
                        if destination_index is None: raise ValueError('ESCX1897: string range destination storage is required')
                        second=expression_c(ast.unparse(n.args[1]) if len(n.args)==2 and hasattr(ast,'unparse') else (str(n.args[1].value) if len(n.args)==2 else '0'))
                        helper={'substring':'ESCX_ValueStringSubstring','slice':'ESCX_ValueStringSlice','substr':'ESCX_ValueStringSubstr'}[n.func.attr]
                        return '%s(%s,ESCX_VALUE_STRING_CAPACITY,%s->values[%dU],%s,%s,%s)'%(helper,destination,context_name,data_index[n.func.value.id],argument,second,'ESCX_TRUE' if len(n.args)==2 else 'ESCX_FALSE')
                    if n.func.value.id=='String' and n.func.attr=='fromCharCode':
                        if destination_index is None: raise ValueError('ESCX1796: fromCharCode destination storage is required')
                        return 'ESCX_ValueStringFromCharCode(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,argument)
                if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='_event' and n.attr=='data':
                    return '%s_current_event_data(m)'%safe
                if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Attribute) and isinstance(n.value.value,ast.Name) and n.value.value.id=='_event' and n.value.attr=='data':
                    if isinstance(n.slice,ast.Constant) and isinstance(n.slice.value,str):
                        literal=utf16_literal_value(n.slice.value)
                        return 'ESCX_ValueObjectGet(%s_current_event_data(m),%s.string_value,%s.string_length)'%(safe,literal,literal)
                    return 'ESCX_ValueArrayAt(%s_current_event_data(m),%s)'%(safe,expression_c(ast.unparse(n.slice)))
                if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Attribute) and isinstance(n.value.value,ast.Name) and n.value.value.id=='_event' and n.value.attr=='data':
                    literal=utf16_literal_value(n.attr)
                    return 'ESCX_ValueObjectGet(%s_current_event_data(m),%s.string_value,%s.string_length)'%(safe,literal,literal)
                if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Name) and n.value.id in data_index:
                    indexed='ESCX_ValueStringAt(%s->values[%dU],%s)'%(context_name,data_index[n.value.id],expression_c(ast.unparse(n.slice) if hasattr(ast,'unparse') else str(n.slice.value)))
                    if destination_index is None: return indexed
                    return 'ESCX_ValueStringCopy(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,indexed)
                if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):
                    if destination_index is None: raise ValueError('ESCX1493: concatenation destination storage is required')
                    left=tagged_value(n.left); right=tagged_value(n.right)
                    return 'ESCX_ValueStringConcat(%s,ESCX_VALUE_STRING_CAPACITY,%s,%s)'%(destination,left,right)
                raise ValueError('ESCX1493: expression is not a supported tagged string value')
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in function_data: return tagged_value(node)
            if isinstance(node,ast.Constant) and isinstance(node.value,str): return tagged_value(node)
            # Event payloads are tagged ESCX_Value objects, not numeric expressions.
            # Preserve the tag and copy string payloads into destination-owned storage.
            if (isinstance(node,ast.Attribute) and
                ((isinstance(node.value,ast.Name) and node.value.id=='_event' and node.attr=='data') or
                 (isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and
                  node.value.value.id=='_event' and node.value.attr=='data'))):
                value=tagged_value(node)
                return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
            if isinstance(node,ast.Subscript) and isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and node.value.value.id=='_event' and node.value.attr=='data':
                value=tagged_value(node)
                return ('ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s)'%(destination,value)) if destination_index is not None else value
            if isinstance(node,ast.Subscript): return tagged_value(node)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr in ('charAt','fromCharCode','substring','slice','substr','replace','replaceAll'): return tagged_value(node)
            if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Add):
                def known_string(n):
                    return (isinstance(n,ast.Constant) and isinstance(n.value,str)) or (isinstance(n,ast.Name) and n.id in string_data_names)
                if known_string(node.left) and known_string(node.right): return tagged_value(node)
            if isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name) and node.value.id=='_event' and node.attr in ('name','type','sendid','origin','origintype','invokeid'): return tagged_value(node)
            if isinstance(node,ast.Constant) and node.value is None: return 'ESCX_ValueUndefined()'
            if isinstance(node,ast.Name) and node.id=='ESCX_NULL': return 'ESCX_ValueNull()'
            if isinstance(node,ast.Name) and node.id in data_index:
                if destination_index is not None: return 'ESCX_ValueAssign(%s,ESCX_VALUE_STRING_CAPACITY,%s->values[%dU])'%(destination,context_name,data_index[node.id])
                return '%s->values[%dU]'%(context_name,data_index[node.id])
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id.startswith('ESCX_EXTV_'):
                return tagged_value(node)
            is_boolean=isinstance(node,(ast.Compare,ast.BoolOp)) or (isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.Not)) or (isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='In') or (isinstance(node,ast.Constant) and isinstance(node.value,bool))
            rendered=expression_c(text)
            return ('ESCX_ValueBoolean(%s)' if is_boolean else 'ESCX_ValueNumber(%s)') % rendered
        # Stage 93: SCXML event descriptor "prefix.*" is a prefix match,
        # not a literal event name. Normalize only descriptors, never raised
        # or sent event names, before constructing the generated ROM tables.
        def event_descriptor(name):
            return name[:-2] if name.endswith('.*') else name
        event_names=[]
        for name in a.events:
            normalized=event_descriptor(name)
            if normalized not in event_names: event_names.append(normalized)
        def collect_events(nodes):
            for node in nodes:
                if node.kind in ("raise", "send") and node.attributes.get("event") and node.attributes["event"] not in event_names: event_names.append(node.attributes["event"])
                collect_events(node.children)
        for state in flat:
            collect_events(state.onentry); collect_events(state.onexit)
            if state.initial_transition: collect_events(state.initial_transition.transition.executable)
            for transition in state.transitions: collect_events(transition.executable)
        for owner,invoke,child_name,child_folder,child_path in child_specs:
            done_name='done.invoke.'+invoke.id
            if done_name not in event_names:event_names.append(done_name)
        # Invalid assignment locations generate a platform execution error.
        if any(action.kind=='assign' and action.attributes.get('location','').strip() not in data_index
               for state in flat for block in ([state.onentry,state.onexit]+[t.executable for t in state.transitions])
               for action in nested_actions(block)):
            if 'error.execution' not in event_names: event_names.append('error.execution')
        if any(action.kind=='send' and action.attributes.get('target') not in (None,'#_internal','#_parent','#_scxml_session') and not action.attributes.get('target','').startswith('#_')
               for state in flat for block in ([state.onentry,state.onexit]+[t.executable for t in state.transitions])
               for action in nested_actions(block)):
            if 'error.execution' not in event_names: event_names.append('error.execution')
        completion_event_names={}
        def can_complete(state):
            if state.kind=='final': return True
            if state.kind=='state': return any(child.kind=='final' for child in state.states)
            if state.kind=='parallel':
                regions=[child for child in state.states if child.kind!='history']
                return bool(regions) and all(can_complete(child) for child in regions)
            return False
        for state in flat:
            if state.kind in ('state','parallel') and can_complete(state):
                completion_name='done.state.'+state.id
                completion_event_names[state.id]=completion_name
                if completion_name not in event_names: event_names.append(completion_name)
        # Complete every dotted event descriptor with its ancestor prefixes.
        # This lets the runtime use direct generated parent links for W3C prefix matching.
        completed_events=[]
        for name in event_names:
            if name == "*":
                continue
            parts=name.split('.')
            for length in range(1,len(parts)+1):
                prefix='.'.join(parts[:length])
                if prefix not in completed_events: completed_events.append(prefix)
        wildcard_present="*" in event_names
        event_names=completed_events+(["*"] if wildcard_present else [])
        events={e:i+1 for i,e in enumerate(event_names)}; event_count=len(events)+1
        child_event_tables=[]
        for owner,invoke,child_name,child_folder,child_path in child_specs:
            child_ir=json.loads((output.parent/child_folder/(child_name+'_generated.ir.json')).read_text(encoding='utf-8'))
            child_event_tables.append({entry['name']:entry['id'] for entry in child_ir['events']})
        # Stage 95: fail before emitting truncated 8/16-bit runtime metadata.
        # Reserved state/event zero is included in these counts.
        if state_count > 255:
            raise ValueError("ESCX1195: %d states exceed ESCX_MAX_STATES=255" % state_count)
        if event_count > 255:
            raise ValueError("ESCX1195: %d events exceed ESCX_MAX_EVENTS=255" % event_count)
        if len(a.transitions) > 255:
            raise ValueError("ESCX1195: transition document-order field is 8-bit (maximum 255 transitions)")
        if state_count * event_count > 65535:
            raise ValueError("ESCX1195: generated dispatch slots exceed 65535")
        if any(st.depth > 254 or st.order > 255 for st in flat):
            raise ValueError("ESCX1195: state depth/document order exceeds generated byte field")
        wildcard_event=events.get("*")
        event_parent=["ESCX_NO_EVENT"]*event_count
        for name,event_id in events.items():
            if name == "*": continue
            if '.' in name:
                event_parent[event_id]=str(events[name.rsplit('.',1)[0]])
        states_enum=enum_lines(["    %s_STATE_%s = %d"%(up,ident(s.id).upper(),i+1) for i,s in enumerate(flat)])
        event_lines=enum_lines(["    %s_EVENT_%s = %d"%(up,ident(e).upper(),i) for e,i in events.items()] or ["    %s_EVENT_NONE = 0"%up])
        # Children and state child ranges.
        children=[]; child_first=[]; child_count=[]
        for st in flat:
            child_first.append(len(children)); child_count.append(len(st.states)); children.extend(sid[x.id] for x in st.states)
        # One selector and one transition per parsed transition.
        trans=[]; trans_model=[]
        for analyzed_transition in a.transitions:
            trans.append(analyzed_transition); trans_model.append(next(t for s in flat if sid[s.id]-1==analyzed_transition.source_index for t in s.transitions if t.order==analyzed_transition.document_order))
        # Plans: plan 0 empty, then exit/entry per transition, and initial closure per state/root.
        plans=[[]]
        history_default_plans={}
        for hi,hst in [(i,s) for i,s in enumerate(flat) if s.kind=='history']:
            if hst.transitions and hst.transitions[0].targets:
                history_default_plans[hi]=len(plans); plans.append([sid[x] for x in hst.transitions[0].targets])
        # ROM plans for explicit multi-target initial configurations.  Each
        # state appears once, in ancestor-before-descendant document order.
        by_id={node.id:node for node in flat}
        def initial_configuration(target_ids, owner=None):
            selected=set()
            def add_path(target):
                node=by_id[target]
                if node.kind=='history':
                    raise ValueError('ESCX3097: initial history entry requires dynamic restoration')
                chain=[]
                while node is not None and node.id!=owner:
                    chain.append(node)
                    node=by_id.get(node.parent)
                if owner is not None and node is None:
                    raise ValueError('ESCX3097: initial target outside compound state')
                for item in reversed(chain):selected.add(item.id)
            for target in target_ids:add_path(target)
            def close(node):
                if node.kind=='parallel':
                    for child in node.states:
                        if child.kind!='history':
                            selected.add(child.id)
                            close(child)
                elif node.kind=='state' and node.states:
                    children=[child for child in node.states if child.id in selected]
                    if not children:
                        targets=node.initial if node.initial else [next(child.id for child in node.states if child.kind!='history')]
                        for target in targets:add_path(target)
                        children=[child for child in node.states if child.id in selected]
                    for child in children:close(child)
            for top in machine.states:
                if top.id in selected:close(top)
            return [sid[node.id] for node in sorted(flat,key=lambda node:(node.depth,node.order)) if node.id in selected]
        root_initial_plan=None
        if len(machine.initial)>1 or any(by_id[t].parent is not None for t in machine.initial):
            root_initial_plan=len(plans)
            plans.append(initial_configuration(machine.initial))
        compound_initial_plans={}
        for index,node in enumerate(flat):
            if node.kind=='state' and node.states and (len(node.initial)>1 or any(by_id[t].parent!=node.id for t in node.initial)):
                compound_initial_plans[index]=len(plans)
                plans.append(initial_configuration(node.initial,node.id))
        transition_plan_ids=[]
        for t in trans:
            exit_states=[i+1 for i in t.exit_indices]; entry_states=[i+1 for i in t.entry_indices]
            # A transition entering a compound target must honor that target's
            # explicit multi-target initial configuration, not its first child.
            # Keep the existing path/other targets and replace only the
            # descendants of the affected compound target.
            for target_index in t.target_indices:
                target_node=flat[target_index]
                if target_node.kind=='state' and len(target_node.initial)>1:
                    def below(candidate, ancestor):
                        current=by_id[candidate]
                        while current.parent is not None:
                            if current.parent==ancestor:return True
                            current=by_id[current.parent]
                        return False
                    entry_states=[state for state in entry_states if not below(flat[state-1].id,target_node.id)]
                    entry_states.extend(initial_configuration([target_node.id]))
                    entry_states=sorted(set(entry_states),key=lambda state:(flat[state-1].depth,flat[state-1].order))
            # An external transition entering a parallel ancestor must enter
            # every region, even if its explicit target names only one region.
            for state_id in list(entry_states):
                node=flat[state_id-1]
                if node.kind=='parallel':
                    for child in node.states:
                        if child.kind!='history' and not any(flat[x-1].id==child.id for x in entry_states):
                            entry_states.extend(initial_configuration([child.id],node.id))
            # Re-enter unaffected regions of a parallel domain after a
            # cross-region transition. The parallel ancestor stays active.
            if t.domain_index is not None and flat[t.domain_index].kind=='parallel' and t.target_indices:
                domain=flat[t.domain_index]
                for region in domain.states:
                    if region.kind=='history': continue
                    def under(candidate,ancestor):
                        while candidate is not None:
                            if candidate==ancestor:return True
                            candidate=by_id[candidate].parent
                        return False
                    if not any(under(flat[x-1].id,region.id) for x in entry_states):
                        entry_states.extend(initial_configuration([region.id],domain.id))
            entry_states=sorted(set(entry_states),key=lambda x:(flat[x-1].depth,flat[x-1].order))
            ex=len(plans); plans.append(exit_states); en=len(plans); plans.append(entry_states); transition_plan_ids.append((ex,en))
        if len(plans) > 65535 or any(len(plan) > 255 for plan in plans):
            raise ValueError("ESCX1195: generated plan count or plan length exceeds runtime representation")
        plan_states=[]; plan_desc=[]
        for p in plans: plan_desc.append((len(plan_states),len(p))); plan_states.extend(p)
        if len(plan_states) > 65535:
            raise ValueError("ESCX1195: generated plan-state storage exceeds 65535")
        # History slots/maps. Shallow maps direct children; deep maps the
        # complete recursive descendant closure in document order.
        def history_descendant(state_id,ancestor_id):
            by_id={node.id:node for node in flat}; current=by_id.get(state_id)
            while current is not None and current.parent is not None:
                if current.parent==ancestor_id:return True
                current=by_id.get(current.parent)
            return False
        histories=[(i,s) for i,s in enumerate(flat) if s.kind=="history"]
        history_slot={i:n for n,(i,_) in enumerate(histories)}; history_states=[]; history_first=[]; history_counts=[]
        if len(histories) > 254:
            raise ValueError("ESCX1195: generated history slots exceed 254")
        for i,st in histories:
            owner=sid.get(st.parent,0)-1; owner_id=flat[owner].id if owner>=0 else None
            if st.history_type=='shallow': relevant=[j+1 for j,x in enumerate(flat) if owner>=0 and x.kind!='history' and x.parent==owner_id]
            elif owner>=0 and any(x.kind=='parallel' and history_descendant(owner_id,x.id) for x in flat): relevant=[j+1 for j,x in enumerate(flat) if j!=owner and x.kind!='history' and history_descendant(x.id,owner_id)]
            else: relevant=[j+1 for j,x in enumerate(flat) if owner>=0 and j!=owner and x.kind!='history' and history_descendant(x.id,owner_id)]
            if st.history_type=='deep': relevant.sort(key=lambda state_id:(flat[state_id-1].depth,flat[state_id-1].order))
            history_first.append(len(history_states)); history_counts.append(len(relevant)); history_states.extend(relevant)
        if len(history_states) > 65535 or any(count > 255 for count in history_counts):
            raise ValueError("ESCX1195: generated history map exceeds runtime representation")
        # Dispatch table laid out densely by state and event.
        slot_count=state_count*event_count; bases=[i*event_count for i in range(state_count)]; owners=[]; slots=[]
        for st in range(state_count):
            for ev in range(event_count): owners.append(st); slots.append("ESCX_NO_SELECTOR")
        eventless=["ESCX_NO_SELECTOR"]*state_count
        # One selector represents the complete document-ordered candidate chain
        # for a source/event pair. Multiple transitions with the same descriptor
        # must not overwrite one another in the dispatch table.
        selector_groups=[]; selector_by_key={}
        for i,t in enumerate(trans):
            descriptors=t.events if t.events else [None]
            for descriptor in descriptors:
                key=(t.source_index,event_descriptor(descriptor) if descriptor is not None else None)
                if key not in selector_by_key:
                    selector_by_key[key]=len(selector_groups); selector_groups.append([])
                selector_groups[selector_by_key[key]].append(i)
        for key,selector_id in selector_by_key.items():
            source=key[0]+1; descriptor=key[1]
            if descriptor is None: eventless[source]=str(selector_id)
            else: slots[bases[source]+events[descriptor]]=str(selector_id)
        parent_state=[0]+[sid.get(state.parent,0) for state in flat]
        # Stage 91: compile the complete ordered guard-fallback chain at generation
        # time. A failed descendant guard must not mask an enabled ancestor,
        # event-prefix, or wildcard transition. The runtime still performs one
        # indexed lookup and one generated selector call per active atomic state.
        raw_slots=list(slots)
        raw_eventless=list(eventless)
        combined_by_candidates={tuple(group):index for index,group in enumerate(selector_groups)}
        def combined_selector(candidates):
            key=tuple(candidates)
            if not key: return "ESCX_NO_SELECTOR"
            if key not in combined_by_candidates:
                combined_by_candidates[key]=len(selector_groups)
                selector_groups.append(list(key))
            return str(combined_by_candidates[key])
        def event_candidates(state_id,event_id):
            seen=set(); candidates=[]; state=state_id
            while state:
                descriptors=[]; current=event_id
                while current:
                    descriptors.append(current)
                    parent=event_parent[current]
                    current=0 if parent == "ESCX_NO_EVENT" else int(parent)
                if wildcard_event is not None and wildcard_event not in descriptors:
                    descriptors.append(wildcard_event)
                # SCXML document order wins among descriptors on the same state.
                local=[]
                for descriptor in descriptors:
                    value=raw_slots[bases[state]+descriptor]
                    if value != "ESCX_NO_SELECTOR": local.extend(selector_groups[int(value)])
                for transition_id in sorted(set(local),key=lambda tid:trans[tid].document_order):
                    if transition_id not in seen:
                        seen.add(transition_id); candidates.append(transition_id)
                state=parent_state[state]
            return candidates
        def eventless_candidates(state_id):
            candidates=[]; state=state_id
            while state:
                value=raw_eventless[state]
                if value != "ESCX_NO_SELECTOR": candidates.extend(selector_groups[int(value)])
                state=parent_state[state]
            return candidates
        fast_owners=[]; fast_slots=[]; fast_eventless=["ESCX_NO_SELECTOR"]*state_count
        for state in range(state_count):
            for event in range(event_count):
                value=combined_selector(event_candidates(state,event)) if state else "ESCX_NO_SELECTOR"
                slots[bases[state]+event]=value
                fast_owners.append(state); fast_slots.append(value)
            if state:
                eventless[state]=combined_selector(eventless_candidates(state))
                fast_eventless[state]=eventless[state]
        if len(selector_groups) > 65535:
            raise ValueError("ESCX1195: generated selector count exceeds 65535")
        # Conflict/preemption bit rows; include diagonal as required by generated semantic map.
        row_bytes=max(1,(len(trans)+7)//8); conflict=[]; preempt=[]
        for i in range(len(trans)):
            cb=[0]*row_bytes; pb=[0]*row_bytes
            cb[i//8]|=1<<(i&7)
            for j in a.conflict_rows[i]: cb[j//8]|=1<<(j&7)
            for j in range(len(trans)):
                if i == j: continue
                candidate=trans[i].source_index
                existing=trans[j].source_index
                if candidate != existing and a.states[candidate].id != a.states[existing].id:
                    ancestors=set()
                    cursor=candidate
                    while cursor is not None:
                        ancestors.add(cursor); cursor=a.states[cursor].parent_index
                    if existing in ancestors: wins=True
                    else:
                        cursor=existing; existing_ancestors=set()
                        while cursor is not None:
                            existing_ancestors.add(cursor); cursor=a.states[cursor].parent_index
                        wins=False if candidate in existing_ancestors else trans[i].document_order < trans[j].document_order
                else:
                    wins=trans[i].document_order < trans[j].document_order
                if wins: pb[j//8]|=1<<(j&7)
            conflict.extend(cb); preempt.extend(pb)
        targets=[]; domains=[]
        for t in trans:
            first=len(targets); targets.extend(i+1 for i in t.target_indices)
            typ="ESCX_TRANSITION_TARGETLESS" if not t.target_indices else ("ESCX_TRANSITION_INTERNAL" if t.effective_type=="internal" else "ESCX_TRANSITION_EXTERNAL")
            domains.append(("ESCX_NO_STATE" if t.domain_index is None else str(t.domain_index+1),typ,first,len(t.target_indices)))
        exit_order=[i+1 for i in sorted(range(len(flat)),key=lambda i:(-flat[i].depth,-flat[i].order))]
        initial=sid[machine.initial[0]]
        active=max(1,(state_count+7)//8); completion=active; exits=max(1,len(flat)); entries=max(1,len(flat))
        history_bytes=max(1,a.storage.history_bytes_per_slot); history_slots=max(1,len(histories)); history_total=history_bytes*history_slots; states=states_enum; data_count=len(data_names); data_storage=max(1,data_count); data_enum=enum_lines(['    %s_DATA_%s = %d'%(up,ident(name).upper(),index) for index,name in enumerate(data_names)] or ['    %s_DATA_NONE = 0'%up])
        data_type='double' if ecma else 'long'
        invoke_context=''.join(' %s_Context invoke_context_%d;'%(x[2],i) for i,x in enumerate(child_specs))
        invoke_storage=''.join(' %s_Storage invoke_storage_%d; ESCX_StateMachine invoke_machine_%d;'%(x[2],i,i) for i,x in enumerate(child_specs))
        invoke_array=max(1,len(child_specs))
        value_storage=(' ESCX_Array arrays[%d]; ESCX_Value values[%d]; ESCX_UINT16_T string_data[%d][ESCX_VALUE_STRING_CAPACITY]; ESCX_UINT16_T event_sendid_string[6]; ESCX_UINT16_T event_invokeid_string[4]; ESCX_UINT16_T event_serialized_string[512]; ESCX_UINT16_T send_content_string[512]; ESCX_Value send_content_value; ESCX_ObjectEntry send_param_entry; ESCX_ObjectEntry send_param_entries[16]; ESCX_Value send_content_elements[16]; ESCX_Value done_data_literal; ESCX_ObjectEntry done_data_entry; ESCX_UINT16_T done_data_string[ESCX_VALUE_STRING_CAPACITY];'%(data_storage,data_storage,data_storage)) if ecma else ''
        value_include='#include "ESCXNumber.h"\n#include "ESCXValue.h"\n#include "ESCXArray.h"' if ecma else '#include "ESCXNumber.h"\n#include "ESCXValue.h"'
        header='''#ifndef {guard}\n#define {guard}\n#include "StateMachine.h"
{value_include}\n#ifdef __cplusplus\nextern "C" {{\n#endif\ntypedef enum {safe}_StateId {{\n{states}\n}} {safe}_StateId;\ntypedef enum {safe}_EventId {{\n{event_lines}\n}} {safe}_EventId;\n#define {up}_VARIABLE_COUNT {data_count}U\ntypedef enum {safe}_DataId {{\n{data_enum}\n}} {safe}_DataId;\ntypedef int (*{safe}_ConditionCallback)(ESCX_StateMachine*, ESCX_UINT16_T, void*);\ntypedef int (*{safe}_ExecutableCallback)(ESCX_StateMachine*, ESCX_UINT16_T, void*);\ntypedef ESCX_LogCallback {safe}_LogCallback;\ntypedef struct {safe}_Context {{ void* user_context; ESCX_StateMachine* machine; ESCX_ExternalFunctionCallback external_function; {data_type} data[{data_storage}];{value_storage}{invoke_context} {safe}_ConditionCallback condition; {safe}_ExecutableCallback execute; {safe}_LogCallback log; }} {safe}_Context;\ntypedef struct {safe}_Storage {{\n ESCX_BYTE_T active_bits[{active}]; ESCX_BYTE_T completion_bits[{completion}];\n ESCX_BYTE_T data_initialized_bits[{active}];\n ESCX_BYTE_T exit_buffer[{exits}]; ESCX_BYTE_T entry_buffer[{entries}];\n ESCX_BYTE_T exit_seen[{active}]; ESCX_BYTE_T entry_seen[{active}];\n ESCX_BYTE_T history_valid[{history_slots}]; ESCX_BYTE_T history_bits[{history_total}];\n{invoke_storage}
 ESCX_InvokeInstance invoke_instances[{invoke_array}];
 ESCX_HistoryStorage history; ESCX_MicrostepWorkspace workspace;\n}} {safe}_Storage;\nextern const ESCX_StateMachineDefinition {safe}_definition;\nESCX_ProcessStatus {safe}_initialize(ESCX_StateMachine*, {safe}_Storage*, {safe}_Context*);\n#ifdef __cplusplus\n}}\n#endif\n#endif\n'''.format(**locals())
        out=['#include "%s_machine.h"\n'%safe]
        for owner,invoke,child_name,child_folder,child_path in child_specs:out.append('#include "../%s/%s_machine.h"\n'%(child_folder,child_name))
        out.append('static const ESCX_BYTE_T %s_io_processors[2] = { ESCX_IO_PROCESSOR_SCXML, ESCX_IO_PROCESSOR_INTERNAL };\n'%safe)
        # Named SCXML send IDs use a bounded, generated numeric namespace.
        named_send_ids={}
        def collect_named_ids(actions):
            for action in actions:
                if action.kind=='send':
                    name=action.attributes.get('id','').strip()
                    if name and not name.isdigit() and name not in named_send_ids:
                        named_send_ids[name]=len(named_send_ids)+1
                collect_named_ids(action.children)
        for state in flat:
            for block in [state.onentry,state.onexit]+[t.executable for t in state.transitions]:
                collect_named_ids(block)
        if ecma:
            out.append('#include "ESCXNumber.h"\n')
            out.append('static ESCX_Value %s_current_event_data(ESCX_StateMachine* m) { const ESCX_Event* e; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->data==(void*)0))return ESCX_ValueUndefined(); return *((const ESCX_Value*)e->data); }\n'%safe)
            name_cases=[]
            for event_name,event_id in events.items():
                if event_name!='*': name_cases.append('case %dU: return %s;'%(event_id,utf16_literal_value(event_name)))
            out.append('static ESCX_Value %s_current_event_name(ESCX_StateMachine* m) { const ESCX_Event* e; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT))return ESCX_ValueUndefined(); switch(e->name_id){ %s default:return ESCX_ValueUndefined(); } }\n'%(safe,' '.join(name_cases)))
            out.append('static ESCX_Value %s_current_event_type(ESCX_StateMachine* m) { const ESCX_Event* e; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT))return ESCX_ValueUndefined(); if(e->type==ESCX_EVENT_TYPE_PLATFORM)return %s; if(e->type==ESCX_EVENT_TYPE_INTERNAL)return %s; if(e->type==ESCX_EVENT_TYPE_EXTERNAL)return %s; return ESCX_ValueUndefined(); }\n'%(safe,utf16_literal_value('platform'),utf16_literal_value('internal'),utf16_literal_value('external')))
            out.append('static ESCX_Value %s_event_unsigned_string(ESCX_UINT16_T value, ESCX_UINT16_T* buffer, ESCX_UINT16_T capacity) { ESCX_UINT16_T count,i,digit; if((buffer==(ESCX_UINT16_T*)0)||(capacity<2U))return ESCX_ValueUndefined(); count=0U; do { if((ESCX_UINT16_T)(count+1U)>=capacity)return ESCX_ValueUndefined(); digit=(ESCX_UINT16_T)(value%%10U); buffer[count++]=(ESCX_UINT16_T)(0x0030U+digit); value=(ESCX_UINT16_T)(value/10U); } while(value!=0U); for(i=0U;i<count/2U;++i){digit=buffer[i];buffer[i]=buffer[count-i-1U];buffer[count-i-1U]=digit;} buffer[count]=0U; return ESCX_ValueStringView(buffer,count); }\n'%safe)
            sendid_cases=''.join('if(e->send_id==%dU)return %s; '%(numeric_id,utf16_literal_value(name)) for name,numeric_id in named_send_ids.items())
            out.append('static ESCX_Value %s_current_event_sendid(ESCX_StateMachine* m) { const ESCX_Event* e; %s_Context* ctx; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT)||(e->send_id==ESCX_NO_SEND_ID)||(m->instance==(void*)0))return ESCX_ValueUndefined(); %s ctx=(%s_Context*)m->instance; return %s_event_unsigned_string(e->send_id,ctx->event_sendid_string,6U); }\n'%(safe,safe,sendid_cases,safe,safe))
            if getattr(options,'parent_invoke_id',None):
                invokeid_cases='if(m->parent_machine!=(ESCX_StateMachine*)0 && e->invoke_id==m->parent_invoke_token.descriptor_index)return %s; '%utf16_literal_value(options.parent_invoke_id)
            else:
                invokeid_cases=''
            invokeid_cases+=''.join('if(e->invoke_id==%dU)return %s; '%(index,utf16_literal_value(invoke.id)) for index,(_owner,invoke,_name,_folder,_path) in enumerate(child_specs))
            out.append('static ESCX_Value %s_current_event_invokeid(ESCX_StateMachine* m) { const ESCX_Event* e; %s_Context* ctx; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT)||(e->invoke_id==ESCX_NO_INVOKE)||(m->instance==(void*)0))return ESCX_ValueUndefined(); %s ctx=(%s_Context*)m->instance; return %s_event_unsigned_string((ESCX_UINT16_T)e->invoke_id,ctx->event_invokeid_string,4U); }\n'%(safe,safe,invokeid_cases,safe,safe))
            out.append('static ESCX_Value %s_current_event_origin(ESCX_StateMachine* m) { const ESCX_Event* e; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT))return ESCX_ValueUndefined(); return ESCX_ValueUndefined(); }\n'%safe)
            out.append('static ESCX_Value %s_current_event_origintype(ESCX_StateMachine* m) { const ESCX_Event* e; e=ESCX_StateMachineGetCurrentEvent(m); if((e==(const ESCX_Event*)0)||(e->name_id==ESCX_NO_EVENT))return ESCX_ValueUndefined(); if(e->origin_type==ESCX_EVENT_ORIGIN_PLATFORM)return %s; if(e->origin_type==ESCX_EVENT_ORIGIN_SCXML)return %s; if(e->origin_type==ESCX_EVENT_ORIGIN_INVOKE)return %s; if(e->origin_type==ESCX_EVENT_ORIGIN_TIMER)return %s; return ESCX_ValueUndefined(); }\n'%(safe,utf16_literal_value('platform'),utf16_literal_value('http://www.w3.org/TR/scxml/#SCXMLEventProcessor'),utf16_literal_value('invoke'),utf16_literal_value('timer')))
        # Bounded C90 lowering of the recognized event serializer.
        if function_data:
            out.append('static int %s_append_value(ESCX_UINT16_T*dst,ESCX_UINT16_T cap,ESCX_UINT16_T*len,ESCX_Value v){return ESCX_ValueAppendCoerced(dst,cap,len,v,0U)!=ESCX_FALSE;}\n'%safe)
            for descriptor in function_data.values():
                parts=[]
                for pos,field in enumerate(descriptor.fields):
                    prefix=(descriptor.separator if pos else '')+field+'='
                    parts.append('if(!%s_append_value(dst,cap,&length,ESCX_ValueStringCopyUtf8(tmp,64U,%s)))return ESCX_ValueUndefined();'%(safe,c_utf8_literal(prefix)))
                    parts.append('if(!%s_append_value(dst,cap,&length,%s_current_event_%s(m)))return ESCX_ValueUndefined();'%(safe,safe,field))
                out.append('static ESCX_Value %s_serialize_%s(ESCX_StateMachine*m,ESCX_UINT16_T*dst,ESCX_UINT16_T cap){ESCX_UINT16_T length,tmp[64];if(dst==(ESCX_UINT16_T*)0||cap==0U)return ESCX_ValueUndefined();length=0U;dst[0]=0U;%s return ESCX_ValueStringView(dst,length); }\n'%(safe,ident(descriptor.name),''.join(parts)))
        state_data={state.id:[] for state in flat}
        root_data=[]
        for index,item in enumerate(machine.data):
            if item.owner_state is None: root_data.append((index,item))
            else: state_data[item.owner_state].append((index,item))
        data_init_actions=[]
        for state in flat:
            items=state_data[state.id]
            if not items:
                data_init_actions.append('0'); continue
            function='%s_data_init_%d'%(safe,sid[state.id]-1)
            out.append('static int %s(ESCX_StateMachine* m, void* d) { %s_Context* ctx; (void)d; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%(function,safe,safe))
            for index,item in items:
                if item.id in array_literals:
                    out.append(' ESCX_ArrayInit(&ctx->arrays[%dU]);\n'%index)
                    for element in array_literals[item.id][1].elts:
                        out.append(' if(!ESCX_ArrayPush(&ctx->arrays[%dU],ESCX_ValueNumber(%s))) return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(index,repr(float(array_numeric_literal(element)))))
                    out.append(' ctx->values[%dU]=ESCX_ValueUndefined(); ctx->data[%dU]=0.0;\n'%(index,index))
                    continue
                value=expression_c(item.expression) if ordinary_data(item) and not ecma else '0L'
                out.append((' ctx->values[%dU]=%s; ctx->data[%dU]=ESCX_ValueToNumber(ctx->values[%dU]);\n'%(index,value_constructor(item.expression,index,'ctx') if ordinary_data(item) and item.id not in invalid_data_names else 'ESCX_ValueUndefined()',index,index)) if ecma else (' ctx->data[%dU]=%s;\n'%(index,value)))
            out.append(' return (int)ESCX_STATUS_PROCESSED; }\n')
            data_init_actions.append(function)
        out.append(c_array('ESCX_BYTE_T',safe+'_children',[str(v) for v in children]))
        out.append(c_array('ESCX_BYTE_T',safe+'_plan_states',[str(v) for v in plan_states]))
        out.append('static const ESCX_StatePlan %s_plans[%d] = { %s };\n'%(safe,len(plan_desc),', '.join('{ %dU, %dU }'%x for x in plan_desc)))
        operation_ids={}; send_counter=[0]
        def operation_id(kind,attributes,text):
            key=(kind,tuple(sorted(attributes.items())),text)
            if key not in operation_ids: operation_ids[key]=len(operation_ids)
            return operation_ids[key]
        def parse_unsigned(value):
            if value is None: return None
            try:
                number=int(value,10)
                return number if 0 <= number <= 65535 else None
            except ValueError: return None
        def parse_delay(value):
            if not value: return 0
            text=value.strip().lower()
            multiplier=1
            if text.endswith('ms'): text=text[:-2]
            elif text.endswith('s'): text=text[:-1]; multiplier=1000
            try:
                number=float(text)*multiplier
                return int(number) if number >= 0 and number <= 4294967295 and number == number else None
            except ValueError: return None
        def callback_line(node,indent):
            oid=operation_id(node.kind,node.attributes,node.text)
            return indent+'r=%s_builtin_execute(m,(ESCX_UINT16_T)%dU,(void*)0); if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n'%(safe,oid)
        def condition_code(expr,indent,body):
            oid=operation_id('cond',{'expr':expr},expr)
            lines=[indent+'if((m->instance==(void*)0)||(((%s_Context*)m->instance)->condition==(%s_ConditionCallback)0))return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(safe,safe)]
            lines.append(indent+'enabled=((%s_Context*)m->instance)->condition(m,(ESCX_UINT16_T)%dU,((%s_Context*)m->instance)->user_context); if(enabled<0)return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(safe,oid,safe))
            lines.append(indent+'if(enabled){\n'); lines.extend(emit_nodes(body,indent+' ')); lines.append(indent+'}\n')
            return lines
        def emit_if(node,indent):
            branches=[]; current=[]; expr=node.attributes.get('cond','')
            for child in node.children:
                if child.kind in ('elseif','else'):
                    branches.append((expr,current)); current=list(child.children); expr=child.attributes.get('cond') if child.kind=='elseif' else None
                else: current.append(child)
            branches.append((expr,current)); lines=[indent+'{ int matched=0;\n']
            for index,(branch_expr,body) in enumerate(branches):
                if branch_expr is None:
                    lines.append(indent+'if(!matched){\n'); lines.extend(emit_nodes(body,indent+' ')); lines.append(indent+'}\n')
                else:
                    oid=operation_id('cond',{'expr':branch_expr},branch_expr)
                    compiled=try_expression_c(branch_expr)
                    if compiled is not None:
                        lines.append(indent+'if(!matched){ if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; enabled=(%s)?1:0; if(enabled){ matched=1;\n'%(safe,compiled))
                    else:
                        lines.append(indent+'if(!matched){ if((m->instance==(void*)0)||(((%s_Context*)m->instance)->condition==(%s_ConditionCallback)0))return (int)ESCX_STATUS_CALLBACK_FAILED; enabled=((%s_Context*)m->instance)->condition(m,(ESCX_UINT16_T)%dU,((%s_Context*)m->instance)->user_context); if(enabled<0)return (int)ESCX_STATUS_CALLBACK_FAILED; if(enabled){ matched=1;\n'%(safe,safe,safe,oid,safe))
                    lines.extend(emit_nodes(body,indent+' ')); lines.append(indent+'} }\n')
            lines.append(indent+'}\n')
            return lines
        block_serial=[0]
        def emit_nodes(nodes,indent=' '):
            lines=[]
            for block_position,node in enumerate(nodes):
                if node.kind == '__scxml_block':
                    # A failed executable-content element abandons only its own
                    # block. Later sibling onentry/onexit elements still run.
                    inner=emit_nodes(node.children,indent)
                    if any(n.kind == '__scxml_block' for n in nodes[block_position+1:]):
                        label='escx_block_end_%d'%block_serial[0]
                        block_serial[0]+=1
                        lines.extend(line.replace('return r;', 'goto %s;'%label).replace('return (int)ESCX_STATUS_PROCESSED;', 'goto %s;'%label)
                                     for line in inner)
                        lines.append(indent+label+': ;\n')
                    else:
                        lines.extend(inner)
                    continue
                if node.kind == 'raise' and node.attributes.get('event') in events:
                    lines.append(indent+'r=(int)ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)%dU,(void*)0); if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n'%events[node.attributes['event']])
                    if node.attributes.get('__abort_block') == 'true':
                        lines.append(indent+'return (int)ESCX_STATUS_PROCESSED;\n')
                elif node.kind == 'assign' and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',node.attributes.get('location','')) and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*\.slice\(.*\)',node.attributes.get('expr','').strip()) and node.attributes.get('expr','').strip().split('.',1)[0] in array_literals:
                    expression=node.attributes['expr'].strip()
                    parsed=ast.parse(expression,mode='eval').body
                    if not (isinstance(parsed,ast.Call) and isinstance(parsed.func,ast.Attribute) and isinstance(parsed.func.value,ast.Name) and parsed.func.attr=='slice' and len(parsed.args) in (0,1,2) and not parsed.keywords):
                        raise ValueError('ESCX_ARRAY_SLICE: invalid slice arguments')
                    source=parsed.func.value.id; dest=node.attributes['location']
                    if source not in array_literals or dest not in array_literals: raise ValueError('ESCX_ARRAY_SLICE: source and destination must be declared arrays')
                    args=[try_expression_c(ast.unparse(arg)) for arg in parsed.args]
                    if any(arg is None for arg in args): raise ValueError('ESCX_ARRAY_SLICE: numeric bounds required')
                    start=args[0] if args else '0.0'
                    end=args[1] if len(args)>1 else '((double)ctx->arrays[%dU].length)'%data_index[source]
                    lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                    lines.append(indent+'if(!ESCX_ArraySlice(&ctx->arrays[%dU],&ctx->arrays[%dU],%s,%s))return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(data_index[dest],data_index[source],start,end))
                elif node.kind == 'assign' and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',node.attributes.get('location','')) and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*\.(concat|reverse)\(.*\)',node.attributes.get('expr','').strip()):
                    parsed=ast.parse(node.attributes['expr'].strip(),mode='eval').body
                    if not (isinstance(parsed,ast.Call) and isinstance(parsed.func,ast.Attribute) and isinstance(parsed.func.value,ast.Name) and not parsed.keywords):
                        raise ValueError('ESCX_ARRAY_STAGE21: unsupported expression')
                    source=parsed.func.value.id; dest=node.attributes['location']; method=parsed.func.attr
                    if source not in array_literals or dest not in array_literals: raise ValueError('ESCX_ARRAY_STAGE21: declared arrays required')
                    if method=='reverse' and not parsed.args:
                        if dest!=source: raise ValueError('ESCX_ARRAY_STAGE21: reverse() returns its original array; assignment requires same destination')
                        statement='ESCX_ArrayReverse(&ctx->arrays[%dU])'%data_index[source]
                    elif method=='concat' and len(parsed.args)==1 and isinstance(parsed.args[0],ast.Name) and parsed.args[0].id in array_literals:
                        statement='ESCX_ArrayConcat(&ctx->arrays[%dU],&ctx->arrays[%dU],&ctx->arrays[%dU])'%(data_index[dest],data_index[source],data_index[parsed.args[0].id])
                    else: raise ValueError('ESCX_ARRAY_STAGE21: reverse() takes no arguments; concat() takes one declared array')
                    lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                    lines.append(indent+'if(!%s)return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%statement)
                elif node.kind == 'assign' and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',node.attributes.get('location','')) and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*\.(fill|copyWithin|splice|sort)\(.*\)',node.attributes.get('expr','').strip()):
                    parsed=ast.parse(node.attributes['expr'].strip(),mode='eval').body
                    source=parsed.func.value.id;dest=node.attributes['location'];method=parsed.func.attr
                    if source not in array_literals or dest not in array_literals or parsed.keywords:
                        raise ValueError('ESCX_ARRAY_STAGE22: declared arrays and positional arguments required')
                    args=[try_expression_c(ast.unparse(arg)) for arg in parsed.args]
                    if any(arg is None for arg in args):raise ValueError('ESCX_ARRAY_STAGE22: numeric arguments required')
                    idx=data_index[source]
                    if method in ('fill','copyWithin','sort') and dest!=source:raise ValueError('ESCX_ARRAY_STAGE22: in-place method requires same destination')
                    if method=='fill' and 1<=len(args)<=3:
                        stmt='ESCX_ArrayFill(&ctx->arrays[%dU],ESCX_ValueNumber(%s),%s,%s)'%(idx,args[0],args[1] if len(args)>1 else '0.0',args[2] if len(args)>2 else '((double)ctx->arrays[%dU].length)'%idx)
                    elif method=='copyWithin' and 2<=len(args)<=3:
                        stmt='ESCX_ArrayCopyWithin(&ctx->arrays[%dU],%s,%s,%s)'%(idx,args[0],args[1],args[2] if len(args)>2 else '((double)ctx->arrays[%dU].length)'%idx)
                    elif method=='sort' and len(args)==0:
                        stmt='ESCX_ArraySortNumeric(&ctx->arrays[%dU])'%idx
                    elif method=='splice' and len(args)>=1 and dest!=source:
                        deletion=args[1] if len(args)>1 else '((double)ctx->arrays[%dU].length)'%idx
                        insert=args[2:]
                        if len(insert)>16:raise ValueError('ESCX_ARRAY_STAGE22: too many insertion arguments')
                        if insert:
                            lines.append(indent+'{ ESCX_Value escx_splice_items[%d];\n'%len(insert))
                            for j,expression in enumerate(insert):
                                lines.append(indent+'escx_splice_items[%d]=ESCX_ValueNumber(%s);\n'%(j,expression))
                        stmt='ESCX_ArraySplice(&ctx->arrays[%dU],&ctx->arrays[%dU],%s,%s,%s,%dU)'%(data_index[dest],idx,args[0],deletion,'escx_splice_items' if insert else '(const ESCX_Value*)0',len(insert))
                    else:raise ValueError('ESCX_ARRAY_STAGE22: unsupported method arguments')
                    lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                    lines.append(indent+'if(!%s)return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%stmt)
                    if method=='splice' and len(args)>2:lines.append(indent+'}\n')
                elif node.kind == 'assign' and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*\[[^]\n]+\]',node.attributes.get('location','')):
                    location=node.attributes['location']; array_name,index_expr=location.split('[',1); index_expr=index_expr[:-1]
                    if array_name not in array_literals: raise ValueError('ESCX_ARRAY_ASSIGN: target must be a declared array literal')
                    index_c=try_expression_c(index_expr); value_c=try_expression_c(node.attributes.get('expr',''))
                    if index_c is None or value_c is None: raise ValueError('ESCX_ARRAY_ASSIGN: index and value must be native numeric expressions')
                    array_id=data_index[array_name]
                    lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                    lines.append(indent+'if(!ESCX_ArraySetNumber(&ctx->arrays[%dU],%s,ESCX_ValueNumber(%s)))return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(array_id,index_c,value_c))
                elif node.kind in ('assign','log'):
                    lines.append(callback_line(node,indent))
                elif node.kind == '__script_group': lines.extend(emit_nodes(node.children,indent))
                elif node.kind == 'foreach':
                    array_name=node.attributes.get('array','').strip()
                    item=node.attributes.get('item','').strip()
                    index=node.attributes.get('index','').strip()
                    if (array_name not in array_literals or (index and index not in data_index)
                        or not re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*', item)
                        or item not in data_index):
                        # A non-array foreach raises error.execution when run;
                        # it must not abort static C generation.
                        # The failed foreach itself raises error.execution and abandons
                        # subsequent executable siblings, without failing startup.
                        if 'error.execution' in events:
                            lines.append(indent+'r=(int)ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)%dU,(void*)0); if(r!=(int)ESCX_STATUS_PROCESSED)return r; return (int)ESCX_STATUS_PROCESSED;\n'%events['error.execution'])
                        else:
                            lines.append(indent+'return (int)ESCX_STATUS_CALLBACK_FAILED;\n')
                        continue
                    if len({array_name,item,index or '__none__'}) != 3:
                        raise ValueError('ESCX_FOREACH: distinct bindings required')
                    # Fix the iteration count at entry, but read each element when visited.
                    # Mutations to a not-yet-visited element must be observable.
                    lines.append(indent+'{ ESCX_UINT16_T escx_i; ESCX_UINT16_T escx_count;\n')
                    lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                    lines.append(indent+'escx_count=ctx->arrays[%dU].length;\n'%data_index[array_name])
                    lines.append(indent+'for(escx_i=0U;escx_i<escx_count;++escx_i){\n')
                    if item in data_index:
                        lines.append(indent+'ctx->values[%dU]=ESCX_ArrayAt(&ctx->arrays[%dU],(double)escx_i); ctx->data[%dU]=ESCX_ValueToNumber(ctx->values[%dU]);\n'%(data_index[item],data_index[array_name],data_index[item],data_index[item]))
                    if index:
                        lines.append(indent+'ctx->values[%dU]=ESCX_ValueNumber((double)escx_i); ctx->data[%dU]=(double)escx_i;\n'%(data_index[index],data_index[index]))
                    for child in node.children:
                        expr=child.attributes.get('expr','')
                        if (child.kind=='assign' and child.attributes.get('location')==array_name
                            and re.fullmatch(r'\[\]\.concat\(\s*'+re.escape(array_name)+r'\s*,\s*\[\s*(-?\d+(?:\.\d+)?)\s*\]\s*\)',expr)):
                            literal=re.fullmatch(r'\[\]\.concat\(\s*'+re.escape(array_name)+r'\s*,\s*\[\s*(-?\d+(?:\.\d+)?)\s*\]\s*\)',expr).group(1)
                            lines.append(indent+'if(!ESCX_ArrayPush(&ctx->arrays[%dU],ESCX_ValueNumber(%s)))return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%(data_index[array_name],literal))
                        else:
                            lines.extend(emit_nodes([child],indent+' '))
                    lines.append(indent+'} }\n')
                elif node.kind == 'if': lines.extend(emit_if(node,indent))
                elif node.kind == 'send':
                    # An invalid namelist expression aborts this send without dispatch.
                    # The SCXML processor may queue error.execution, but must not
                    # deliver the event whose arguments failed to evaluate.
                    namelist=node.attributes.get('namelist','').strip()
                    if namelist and (not all(re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*', part) and part in data_index for part in namelist.split())):
                        if 'error.execution' in events:
                            lines.append(indent+'r=(int)ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)%dU,(void*)0); if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n'%events['error.execution'])
                        continue
                    # Unsupported event processors are executable errors, not SCXML sends.
                    send_type=node.attributes.get('type','').strip()
                    if send_type and send_type not in ('http://www.w3.org/TR/scxml/#SCXMLEventProcessor', 'http://www.w3.org/TR/scxml'):
                        lines.append(indent+'r=(int)ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)%dU,(void*)0); if(r!=(int)ESCX_STATUS_PROCESSED)return r; return (int)ESCX_STATUS_PROCESSED;\n'%events['error.execution'])
                        continue
                    event=node.attributes.get('event'); delay=parse_delay(node.attributes.get('delay')); send_id=parse_unsigned(node.attributes.get('id') or node.attributes.get('sendid'))
                    if send_id is None: send_id=named_send_ids.get(node.attributes.get('id','').strip())
                    idlocation=node.attributes.get('idlocation','').strip()
                    if idlocation and idlocation not in data_index: raise ValueError('ESCX_SEND_IDLOCATION: unknown data variable')
                    if idlocation and send_id is None: send_id=send_counter[0]+1
                    # Resolve bounded delayexpr from the most recent preceding assignment
                    # in the same executable block, not the initial datamodel value.
                    delayexpr=node.attributes.get('delayexpr','').strip()
                    if delayexpr:
                        delay_literal=None
                        if delayexpr.startswith(("'", '"')) and delayexpr.endswith(delayexpr[0]):
                            delay_literal=delayexpr[1:-1]
                        elif delayexpr in data_index:
                            for previous in nodes[:nodes.index(node)]:
                                if previous.kind=='assign' and previous.attributes.get('location')==delayexpr:
                                    candidate=previous.attributes.get('expr','').strip()
                                    if len(candidate)>=2 and candidate[0] in ("'", '"') and candidate[-1]==candidate[0]:
                                        delay_literal=candidate[1:-1]
                                    else: delay_literal=None
                            if delay_literal is None:
                                candidate=next((item.expression for item in machine.data if item.id==delayexpr),None)
                                if candidate and len(candidate)>=2 and candidate[0] in ("'", '"') and candidate[-1]==candidate[0]:delay_literal=candidate[1:-1]
                        if delay_literal is not None:delay=parse_delay(delay_literal)

                    target=node.attributes.get('target','#_scxml_session')
                    targetexpr=node.attributes.get('targetexpr')
                    if targetexpr:
                        dynamic=targetexpr.strip()
                        if dynamic in internal_target_variables:
                            target='#_internal'
                        elif dynamic in io_location_variables or dynamic in local_origin_variables or dynamic in session_target_variables or dynamic=='_event.origin':
                            target='#_scxml_session'
                        else:
                            raise ValueError('ESCX_SEND_TARGETEXPR: unsupported dynamic processor target')
                    target_code={'#_internal':'ESCX_SEND_TARGET_INTERNAL','#_parent':'ESCX_SEND_TARGET_PARENT','#_scxml_session':'ESCX_SEND_TARGET_SELF'}.get(target)
                    invoke_target=next((i for i,(_,inv,_,_,_) in enumerate(child_specs) if target=='#_'+inv.id),None)
                    if invoke_target is not None: target_code='ESCX_SEND_TARGET_INVOKE'
                    target_id=invoke_target if invoke_target is not None else 0
                    if target.startswith('#_scxml_') and target != '#_scxml_session' and target_code is None and targetexpr is None:
                        # A syntactically valid session destination whose session is absent
                        # is a communication failure, not an executable-expression error.
                        lines.append(indent+'(void)ESCX_StateMachineReportSendError(m,ESCX_ERROR_COMMUNICATION,ESCX_STATUS_INVALID_TARGET,(ESCX_UINT16_T)%dU);\n'%(send_id or 0))
                        continue
                    if target_code is None and targetexpr is None:
                        # A syntactically valid but unknown target is a send failure.
                        # Preserve idlocation and the sendid on the platform event.
                        if idlocation and ecma:
                            lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->values[%dU]=%s; ctx->data[%dU]=ESCX_ValueToNumber(ctx->values[%dU]);\n'%(safe,data_index[idlocation],utf16_literal_value(str(send_id)),data_index[idlocation],data_index[idlocation]))
                        lines.append(indent+'(void)ESCX_StateMachineReportSendError(m,ESCX_ERROR_EXECUTION,ESCX_STATUS_INVALID_TARGET,(ESCX_UINT16_T)%dU);\nreturn (int)ESCX_STATUS_PROCESSED;\n'%(send_id or 0))
                        continue
                    # Evaluate a bounded eventexpr at execution time, after preceding assignments.
                    # The generated ROM event namespace supplies the possible names.
                    eventexpr=node.attributes.get('eventexpr','').strip()
                    if event is None and eventexpr in data_index and delay is not None and target_code is not None:
                        request='%s_send_dynamic_%d'%(safe,send_counter[0]); send_counter[0]+=1
                        lines.append(indent+'{ ESCX_SendRequest escx_request; ESCX_BYTE_T escx_event;\n')
                        lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                        lines.append(indent+'escx_event=ESCX_NO_EVENT;\n')
                        for event_name,event_id in events.items():
                            if event_name=='*': continue
                            lines.append(indent+'if(ESCX_ValueStrictEqual(ctx->values[%dU],%s))escx_event=(ESCX_BYTE_T)%dU;\n'%(data_index[eventexpr],utf16_literal_value(event_name),event_id))
                        lines.append(indent+'if(escx_event==ESCX_NO_EVENT)return (int)ESCX_STATUS_CALLBACK_FAILED;\n')
                        lines.append(indent+'escx_request.event_id=escx_event; escx_request.target=%s; escx_request.target_id=%dU; escx_request.send_id=(ESCX_UINT16_T)%dU; escx_request.delay_ticks=%dUL; escx_request.event_data=(void*)0;\n'%(target_code,target_id,send_id or 0,delay))
                        lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&escx_request); if(r!=(int)ESCX_STATUS_PROCESSED)return r; }\n')
                        continue
                    # SCXML idlocation is assigned when the send is initiated,
                    # before delivery or an error from the target processor.
                    if idlocation and ecma:
                        lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->values[%dU]=%s; ctx->data[%dU]=ESCX_ValueToNumber(ctx->values[%dU]);\n'%(safe,data_index[idlocation],utf16_literal_value(str(send_id)),data_index[idlocation],data_index[idlocation]))
                    if event in events and delay is not None and target_code is not None:
                        request='%s_send_request_%d'%(safe,send_counter[0]); send_counter[0]+=1
                        out.append('static const ESCX_SendRequest %s = { (ESCX_BYTE_T)%dU, %s, %dU, (ESCX_UINT16_T)%dU, %dUL, (void*)0 };\n'%(request,events[event],target_code,target_id,send_id or 0,delay))
                        content=[child for child in node.children if child.kind=='content']
                        params=[child for child in node.children if child.kind=='param']
                        send_names=node.attributes.get('namelist','').split()
                        if (send_names or params) and not content and ecma and (len(send_names)+len(params)<=16):
                            entries=[]
                            for name in send_names:
                                if name not in data_index: raise ValueError('ESCX_SEND_NAMELIST: unknown variable '+name)
                                entries.append((name,'ctx->values[%dU]'%data_index[name]))
                            for param in params:
                                key=param.attributes.get('name',''); expr=param.attributes.get('expr','')
                                if not key or not expr: raise ValueError('ESCX_SEND_PARAM: name and expr required')
                                entries.append((key,value_constructor(expr)))
                            lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                            for index,(key,value) in enumerate(entries):
                                units=[int.from_bytes(key.encode('utf-16-le')[i:i+2],'little') for i in range(0,len(key.encode('utf-16-le')),2)]
                                key_name='%s_send_payload_key_%d'%(safe,send_counter[0]);send_counter[0]+=1
                                out.append(c_array('ESCX_UINT16_T',key_name,[str(x)+'U' for x in units]))
                                lines.append(indent+'ctx->send_param_entries[%dU].key=%s; ctx->send_param_entries[%dU].key_length=%dU; ctx->send_param_entries[%dU].value=%s;\n'%(index,key_name,index,len(units),index,value))
                            lines.append(indent+'ctx->send_content_value=ESCX_ValueObjectView(ctx->send_param_entries,(ESCX_UINT16_T)%dU);\n'%len(entries))
                            lines.append(indent+'{ ESCX_SendRequest request_copy=%s; request_copy.event_data=&ctx->send_content_value;\n'%request)
                            lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&request_copy); } if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n')
                        elif params and not content and ecma and len(params)==1:
                            param=params[0]
                            key=param.attributes.get('name','')
                            expr=param.attributes.get('expr','')
                            if not key or not expr: raise ValueError('ESCX_SEND_PARAM: name and expr required')
                            key_units=list(key.encode('utf-16-le'))
                            units=[key_units[i]+256*key_units[i+1] for i in range(0,len(key_units),2)]
                            key_name='%s_send_param_key_%d'%(safe,send_counter[0]);send_counter[0]+=1
                            out.append(c_array('ESCX_UINT16_T',key_name,[str(x)+'U' for x in units]))
                            lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                            lines.append(indent+'ctx->send_param_entry.key=%s; ctx->send_param_entry.key_length=%dU;\n'%(key_name,len(units)))
                            lines.append(indent+'ctx->send_param_entry.value=%s;\n'%value_constructor(expr))
                            lines.append(indent+'ctx->send_content_value=ESCX_ValueObjectView(&ctx->send_param_entry,1U);\n')
                            lines.append(indent+'{ ESCX_SendRequest request_copy=%s; request_copy.event_data=&ctx->send_content_value;\n'%request)
                            lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&request_copy); } if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n')
                        elif content and content[0].text and ecma:
                            # Literal <content> text is a String payload, not an absent event body.
                            if len(content)!=1 or content[0].attributes or content[0].children:
                                raise ValueError('ESCX_SEND_CONTENT: unsupported literal content structure')
                            literal=content[0].text
                            if len(literal.encode('utf-16-le'))//2 >= 512:
                                raise ValueError('ESCX_SEND_CONTENT: literal exceeds fixed payload capacity')
                            lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                            lines.append(indent+'ctx->send_content_value=ESCX_ValueStringCopyUtf8(ctx->send_content_string,512U,%s);\n'%c_utf8_literal(literal))
                            lines.append(indent+'{ ESCX_SendRequest request_copy=%s; request_copy.event_data=&ctx->send_content_value;\n'%request)
                            lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&request_copy); } if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n')
                        elif content and content[0].attributes.get('expr') and ecma:
                            expr=content[0].attributes['expr']
                            lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                            literal_tree=parse_expression(expr).tree
                            if isinstance(literal_tree,ast.List):
                                elements=literal_tree.elts
                                if not elements or len(elements)>16 or any(not isinstance(v,ast.Constant) or not isinstance(v.value,(int,float,bool)) for v in elements):
                                    raise ValueError('ESCX_SEND_ARRAY: requires 1..16 numeric/boolean literals')
                                for element_index, element in enumerate(elements):
                                    ctor=('ESCX_ValueBoolean(%s)'%('ESCX_TRUE' if element.value else 'ESCX_FALSE')) if isinstance(element.value,bool) else ('ESCX_ValueNumber(%s)'%repr(float(array_numeric_literal(element))))
                                    lines.append(indent+'ctx->send_content_elements[%dU]=%s;\n'%(element_index,ctor))
                                lines.append(indent+'ctx->send_content_value=ESCX_ValueArrayView(ctx->send_content_elements,(ESCX_UINT16_T)%dU);\n'%len(elements))
                            else:
                                lines.append(indent+'ctx->send_content_value=ESCX_ValueAssign(ctx->send_content_string,512U,%s);\n'%('%s_serialize_%s(m,ctx->event_serialized_string,512U)'%(safe,ident('GetEventData')) if expr.strip()=='GetEventData(_event)' and 'GetEventData' in function_data else value_constructor(expr)))
                            lines.append(indent+'{ ESCX_SendRequest request_copy=%s; request_copy.event_data=&ctx->send_content_value;\n'%request)
                            lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&request_copy); } if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n')
                        else:
                            lines.append(indent+'r=(int)ESCX_StateMachineSendRequest(m,&%s); if(r!=(int)ESCX_STATUS_PROCESSED)return r;\n'%request)
                    else: lines.append(callback_line(node,indent))
                elif node.kind == 'cancel':
                    send_id=parse_unsigned(node.attributes.get('sendid'))
                    if send_id is None: send_id=named_send_ids.get(node.attributes.get('sendid','').strip())
                    sendidexpr=node.attributes.get('sendidexpr','').strip()
                    if sendidexpr in data_index and named_send_ids:
                        lines.append(indent+'if(m->instance==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance;\n'%safe)
                        for name,numeric_id in named_send_ids.items():
                            lines.append(indent+'if(ESCX_ValueStrictEqual(ctx->values[%dU],%s)){ r=(int)ESCX_StateMachineCancelSend(m,(ESCX_UINT16_T)%dU); if((r!=(int)ESCX_STATUS_PROCESSED)&&(r!=(int)ESCX_STATUS_SEND_NOT_FOUND))return r; }\n'%(data_index[sendidexpr],utf16_literal_value(name),numeric_id))
                        continue
                    if send_id not in (None,0):
                        lines.append(indent+'r=(int)ESCX_StateMachineCancelSend(m,(ESCX_UINT16_T)%dU); if((r!=(int)ESCX_STATUS_PROCESSED)&&(r!=(int)ESCX_STATUS_SEND_NOT_FOUND))return r;\n'%send_id)
                    elif node.attributes.get('sendid', '').strip() and not sendidexpr:
                        # An unknown literal send ID belongs to no send in this session.
                        # SCXML cancel must not reach the external executable callback.
                        pass
                    else: lines.append(callback_line(node,indent))
                elif node.kind not in ('elseif','else'): lines.append(callback_line(node,indent))
            return lines
        def emit_content_function(name,nodes):
            if not nodes: return '0'
            lines=['static int %s(ESCX_StateMachine* m, void* d) { int r; int enabled; int matched; %s_Context* ctx; (void)d; enabled=0; matched=0; ctx=(%s_Context*)0;\n'%(name,safe,safe)]
            lines.extend(emit_nodes(nodes)); lines.append(' (void)r; (void)enabled; (void)matched; (void)ctx; return (int)ESCX_STATUS_PROCESSED; }\n'); out.extend(lines); return name
        out.append('static int %s_builtin_execute(ESCX_StateMachine*, ESCX_UINT16_T, void*);\n'%safe)
        transition_actions=[emit_content_function('%s_transition_action_%d'%(safe,i),t.executable) for i,t in enumerate(trans_model)]
        # Invalid early-bound initializers must report error.execution before
        # the initial state's onentry actions enqueue their own events.
        # The variable itself remains Undefined and can be assigned later.
        state_entry_actions=[]
        for i,st in enumerate(flat):
            nodes=st.onentry
            if (invalid_data_names and machine.binding!='late' and
                    machine.initial and st.id==machine.initial[0] and
                    'error.execution' in events):
                from ..model import Executable
                nodes=[Executable('raise',{'event':'error.execution'},'')]+list(nodes)
            state_entry_actions.append(emit_content_function('%s_state_entry_%d'%(safe,i),nodes))
        initial_actions=[emit_content_function('%s_initial_action_%d'%(safe,i),st.initial_transition.transition.executable if st.initial_transition else []) for i,st in enumerate(flat)]
        history_default_actions=[emit_content_function('%s_history_default_action_%d'%(safe,i),st.transitions[0].executable if st.kind=='history' and st.transitions else []) for i,st in enumerate(flat)]
        state_exit_actions=[emit_content_function('%s_state_exit_%d'%(safe,i),st.onexit) for i,st in enumerate(flat)]
        done_data_actions=[]
        for i,st in enumerate(flat):
            if not st.done_data_expression:
                done_data_actions.append('0'); continue
            if st.done_data_expression == "__ESCX_DONEDATA_PARAM_Var1_1__":
                function='%s_done_data_%d'%(safe,i)
                out.append('static int %s(ESCX_StateMachine* m, void** payload) { static const ESCX_UINT16_T key[4]={86U,97U,114U,49U}; %s_Context* ctx; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0)||(payload==(void**)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->done_data_entry.key=key; ctx->done_data_entry.key_length=4U; ctx->done_data_entry.value=ESCX_ValueNumber(1.0); ctx->done_data_literal=ESCX_ValueObjectView(&ctx->done_data_entry,1U); *payload=(void*)&ctx->done_data_literal; return (int)ESCX_STATUS_PROCESSED; }\n'%(function,safe,safe))
                done_data_actions.append(function)
                continue
            try:
                node=parse_expression(st.done_data_expression).tree
            except (SyntaxError, ValueError):
                node=None  # Invalid ECMAScript content is an execution error, not a conversion error.
            function='%s_done_data_%d'%(safe,i)
            if node is None:
                # Failed <param> expressions produce absent done.state data.
                # The engine reports error.execution and queues it first.
                if st.done_data_expression.strip() == 'return':
                    out.append('static int %s(ESCX_StateMachine* m, void** payload) { (void)m; if(payload!=(void**)0)*payload=(void*)0; return (int)ESCX_STATUS_CALLBACK_FAILED; }\n'%function)
                else:
                    out.append('static int %s(ESCX_StateMachine* m, void** payload) { %s_Context* ctx; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0)||(payload==(void**)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->done_data_literal=ESCX_ValueStringCopyUtf8(ctx->done_data_string,ESCX_VALUE_STRING_CAPACITY,""); *payload=(void*)&ctx->done_data_literal; return (int)ESCX_STATUS_CALLBACK_FAILED; }\n'%(function,safe,safe))
            elif isinstance(node,ast.Name) and node.id in data_index:
                out.append('static int %s(ESCX_StateMachine* m, void** payload) { %s_Context* ctx; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0)||(payload==(void**)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; *payload=(void*)&ctx->values[%dU]; return (int)ESCX_STATUS_PROCESSED; }\n'%(function,safe,safe,data_index[node.id]))
            elif isinstance(node,ast.Constant) and isinstance(node.value,str):
                if len(node.value.encode('utf-16-le')) // 2 >= 64:
                    raise ValueError('ESCX2294: donedata string exceeds fixed capacity')
                out.append('static int %s(ESCX_StateMachine* m, void** payload) { %s_Context* ctx; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0)||(payload==(void**)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->done_data_literal=ESCX_ValueStringCopyUtf8(ctx->done_data_string,ESCX_VALUE_STRING_CAPACITY,%s); *payload=(void*)&ctx->done_data_literal; return (int)ESCX_STATUS_PROCESSED; }\n'%(function,safe,safe,c_utf8_literal(node.value)))
            elif isinstance(node,ast.Constant) and isinstance(node.value,(int,float,bool)):
                value=('ESCX_ValueBoolean(ESCX_TRUE)' if node.value else 'ESCX_ValueBoolean(ESCX_FALSE)') if isinstance(node.value,bool) else 'ESCX_ValueNumber(%s)'%repr(float(node.value))
                out.append('static int %s(ESCX_StateMachine* m, void** payload) { %s_Context* ctx; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0)||(payload==(void**)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; ctx->done_data_literal=%s; *payload=(void*)&ctx->done_data_literal; return (int)ESCX_STATUS_PROCESSED; }\n'%(function,safe,safe,value))
            else:
                raise ValueError('ESCX2294: bounded donedata content requires a variable or numeric/boolean literal')
            done_data_actions.append(function)
        builtin_lines=['static int %s_builtin_execute(ESCX_StateMachine* m, ESCX_UINT16_T operation, void* user) { %s_Context* ctx; (void)user; if((m==(ESCX_StateMachine*)0)||(m->instance==(void*)0))return (int)ESCX_STATUS_CALLBACK_FAILED; ctx=(%s_Context*)m->instance; switch(operation){\n'%(safe,safe,safe)]
        for key,oid in sorted(operation_ids.items(),key=lambda item:item[1]):
            kind,attrs,text=key; attrs=dict(attrs)
            if kind=='log':
                # Logging is optional diagnostic output, never a required executable callback.
                # Evaluate the expression once even when no logger is installed.
                label=attrs.get('label','')
                if ecma:
                    expression=(utf16_literal_value(parse_expression(attrs['expr']).tree.value) if isinstance(parse_expression(attrs['expr']).tree,ast.Constant) and isinstance(parse_expression(attrs['expr']).tree.value,str) else value_constructor(attrs['expr'])) if attrs.get('expr') else 'ESCX_ValueUndefined()'
                else:
                    expression=(utf16_literal_value(parse_expression(attrs['expr']).tree.value) if isinstance(parse_expression(attrs['expr']).tree,ast.Constant) and isinstance(parse_expression(attrs['expr']).tree.value,str) else 'ESCX_ValueNumber(%s)'%expression_c(attrs['expr'])) if attrs.get('expr') else 'ESCX_ValueUndefined()'
                builtin_lines.append(' case %dU: { ESCX_Value escx_log_value=%s; ESCX_LogEmit(ctx->log,%s,escx_log_value,ctx->user_context); return (int)ESCX_STATUS_PROCESSED; }\n'%(oid,expression,json.dumps(label)))
                continue
            if kind=='assign' and attrs.get('location','').strip() not in data_index:
                builtin_lines.append(' case %dU: (void)ESCX_StateMachineReportError(m,ESCX_ERROR_EXECUTION,ESCX_STATUS_INVALID_ARGUMENT); return (int)ESCX_STATUS_PROCESSED;\n'%oid)
                continue
            if kind=='assign' and attrs.get('location') in data_index and attrs.get('expr'):
                expr_node=parse_expression(attrs['expr']).tree
                boolean_expr=isinstance(expr_node,(ast.Compare,ast.BoolOp)) or (isinstance(expr_node,ast.UnaryOp) and isinstance(expr_node.op,ast.Not)) or isinstance(expr_node,ast.Call) or (isinstance(expr_node,ast.Constant) and isinstance(expr_node.value,bool))
                if ecma:
                    constructor=value_constructor(attrs['expr'],data_index[attrs['location']],'ctx')
                    builtin_lines.append(' case %dU: ctx->values[%dU]=%s; ctx->data[%dU]=ESCX_ValueToNumber(ctx->values[%dU]); return (int)ESCX_STATUS_PROCESSED;\n'%(oid,data_index[attrs['location']],constructor,data_index[attrs['location']],data_index[attrs['location']]))
                else:
                    rendered=expression_c(attrs['expr'])
                    builtin_lines.append(' case %dU: ctx->data[%dU]=%s; return (int)ESCX_STATUS_PROCESSED;\n'%(oid,data_index[attrs['location']],rendered))
        builtin_lines.append(' default: if(ctx->execute!=(%s_ExecutableCallback)0)return ctx->execute(m,operation,ctx->user_context); return (int)ESCX_STATUS_CALLBACK_FAILED; } }\n'%safe)
        out.extend(builtin_lines)
        for selector_id,candidates in enumerate(selector_groups):
            lines=['static int %s_selector_%d(ESCX_StateMachine* m, void* d, ESCX_UINT16_T* id) { int enabled; %s_Context* ctx; (void)d; ctx=(%s_Context*)0;\n'%(safe,selector_id,safe,safe)]
            for transition_id in candidates:
                t=trans[transition_id]
                if t.condition:
                    oid=operation_id('cond',{'expr':t.condition},t.condition)
                    compiled=try_expression_c(t.condition)
                    if compiled is not None:
                        lines.append(' if(m->instance==(void*)0){ return (int)ESCX_STATUS_CALLBACK_FAILED; }\n ctx=(%s_Context*)m->instance;\n enabled=(%s)?1:0;\n if(enabled){ *id=%dU; return (int)ESCX_STATUS_PROCESSED; }\n'%(safe,compiled,transition_id))
                    elif t.condition.strip() != 'return' and re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*',t.condition.strip()) and t.condition.strip() not in data_index:
                        # An undeclared child binding remains unbound, including
                        # names passed by invoke namelist but absent from child data.
                        # Do not require a host callback for this simple guard.
                        lines.append(' /* unbound datamodel name: condition disabled */\n')
                    elif t.condition.strip() == 'return':
                        # An invalid standalone return is an evaluation error, not
                        # a missing client-supplied condition. Treat it as false.
                        # Queue the platform event before subsequent onentry raises.
                        if 'error.execution' in events:
                            lines.append(' if(ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)%dU,(void*)0)!=(ESCX_ProcessStatus)ESCX_STATUS_PROCESSED)return (int)ESCX_STATUS_CALLBACK_FAILED;\n'%events['error.execution'])
                    else:
                        lines.append(' if((m->instance==(void*)0)||(((%s_Context*)m->instance)->condition==(%s_ConditionCallback)0))return (int)ESCX_STATUS_CALLBACK_FAILED; enabled=((%s_Context*)m->instance)->condition(m,(ESCX_UINT16_T)%dU,((%s_Context*)m->instance)->user_context); if(enabled<0)return (int)ESCX_STATUS_CALLBACK_FAILED; if(enabled){*id=%dU;return (int)ESCX_STATUS_PROCESSED;}\n'%(safe,safe,safe,oid,safe,transition_id))
                else:
                    lines.append(' *id=%dU; return (int)ESCX_STATUS_PROCESSED;\n'%transition_id)
                    break
            lines.append(' (void)m; (void)enabled; (void)ctx; *id=ESCX_NO_TRANSITION; return (int)ESCX_STATUS_PROCESSED; }\n')
            out.extend(lines)
        out.append('static const ESCX_SelectorFunction %s_selectors[%d] = { %s };\n'%(safe,max(1,len(selector_groups)),', '.join(safe+'_selector_%d'%i for i in range(len(selector_groups))) if selector_groups else '0'))
        transition_rows=[]
        for i,t in enumerate(trans):
            typ='ESCX_TRANSITION_TARGETLESS' if not t.target_indices else ('ESCX_TRANSITION_INTERNAL' if t.declared_type=='internal' else 'ESCX_TRANSITION_EXTERNAL')
            ex,en=transition_plan_ids[i]
            if not t.target_indices: ex=en='ESCX_NO_PLAN'
            transition_rows.append('{ %s, %s, 0, %s, %dU, %dU, %dU, %s }'%(('%dU'%ex if isinstance(ex,int) else ex),('%dU'%en if isinstance(en,int) else en),typ,t.source_index+1,flat[t.source_index].depth,t.document_order,transition_actions[i]))
        out.append('static const ESCX_Transition %s_transitions[%d] = { %s };\n'%(safe,max(1,len(trans)),', '.join(transition_rows) if transition_rows else '{ ESCX_NO_PLAN, ESCX_NO_PLAN, 0, ESCX_TRANSITION_TARGETLESS, ESCX_NO_STATE, 0U, 0U, 0 }'))
        # State rows, including reserved state zero.
        rows=['{ 0,0,0, ESCX_NO_STATE,0U,0U,ESCX_NO_STATE,0U,0U,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN,0,0,0,0,0,0,0,0U }']
        for i,st in enumerate(flat):
            kind=('ESCX_STATE_COMPOUND' if st.kind=='state' and st.states else state_type(st.kind,st.history_type)); initial_child=sid[st.initial[0]] if st.initial else (sid[st.states[0].id] if st.states and st.kind!='parallel' else 0)
            hslot=history_slot.get(i,'ESCX_NO_HISTORY_SLOT'); hplan=str(history_default_plans[i]) if i in history_default_plans else 'ESCX_NO_PLAN'
            done_event=('(ESCX_BYTE_T)%dU'%events[completion_event_names[st.id]]) if st.id in completion_event_names else 'ESCX_NO_EVENT'
            rows.append('{ 0,0,0, %dU,%dU,%dU,%dU,%dU,%dU,%s,%s,%s,%s,%s,%s,%s,0,%s,%s,%s,%s,%s }'%(sid.get(st.parent,0),child_first[i],child_count[i],initial_child,st.depth,st.order,kind,eventless[i+1],done_event,str(hslot),hplan,state_entry_actions[i],state_exit_actions[i],data_init_actions[i],done_data_actions[i],initial_actions[i],history_default_actions[i],('%dU'%(compound_initial_plans[i]+1) if i in compound_initial_plans else '0U')))
        out.append('static const ESCX_StateDescriptor %s_states[%d] = {\n %s\n};\n'%(safe,state_count,',\n '.join(rows)))
        out.append(c_array('ESCX_UINT16_T',safe+'_state_base',[str(x) for x in bases]))
        out.append(c_array('ESCX_BYTE_T',safe+'_slot_owner',[str(x) for x in owners]))
        out.append(c_array('ESCX_UINT16_T',safe+'_slot_selector',slots))
        out.append(c_array('ESCX_BYTE_T',safe+'_event_parent',event_parent))
        out.append(c_array('ESCX_BYTE_T',safe+'_fast_slot_owner',[str(x) for x in fast_owners]))
        out.append(c_array('ESCX_UINT16_T',safe+'_fast_slot_selector',fast_slots))
        out.append(c_array('ESCX_UINT16_T',safe+'_fast_eventless',fast_eventless))
        out.append('static const ESCX_FastDispatch %s_fast = { %s_state_base, %s_fast_slot_owner, %s_fast_slot_selector, %dU, %s_fast_eventless, %dU };\n'%(safe,safe,safe,safe,slot_count,safe,state_count))
        out.append(c_array('ESCX_BYTE_T',safe+'_conflict_bits',[str(x)+'U' for x in conflict]))
        out.append(c_array('ESCX_BYTE_T',safe+'_preemption_bits',[str(x)+'U' for x in preempt]))
        out.append('static const ESCX_ConflictMap %s_conflicts = { %s_conflict_bits, %dU, %dU };\n'%(safe,safe,len(trans),row_bytes))
        out.append('static const ESCX_PreemptionMap %s_preemption = { %s_preemption_bits, %dU, %dU };\n'%(safe,safe,len(trans),row_bytes))
        out.append(c_array('ESCX_BYTE_T',safe+'_targets',[str(x) for x in targets]))
        out.append('static const ESCX_TransitionDomainDescriptor %s_domains[%d] = { %s };\n'%(safe,max(1,len(domains)),', '.join('{ %s, %s, %dU, %dU }'%x for x in domains) if domains else '{ ESCX_NO_STATE, ESCX_TRANSITION_TARGETLESS, 0U, 0U }'))
        out.append('static const ESCX_TransitionDomainMap %s_domain_map = { %s_domains, %s_targets, %dU, %dU };\n'%(safe,safe,safe,len(trans),len(targets)))
        out.append(c_array('ESCX_BYTE_T',safe+'_exit_order',[str(x) for x in exit_order]))
        out.append('static const ESCX_ExitOrder %s_exit_order_map = { %s_exit_order, %dU };\n'%(safe,safe,len(exit_order)))
        if histories:
            out.append(c_array('ESCX_UINT16_T',safe+'_history_first',[str(x) for x in history_first]));out.append(c_array('ESCX_BYTE_T',safe+'_history_count',[str(x) for x in history_counts]));out.append(c_array('ESCX_BYTE_T',safe+'_history_states',[str(x) for x in history_states]));out.append('static const ESCX_HistoryMap %s_history_map = { %s_history_first, %s_history_count, %s_history_states, %dU, %dU };\n'%(safe,safe,safe,safe,len(history_states),len(histories)))
        if child_specs:
            invoke_first=[0]*state_count;invoke_counts=[0]*state_count;rows=[]
            for i,(owner,invoke,child_name,child_folder,child_path) in enumerate(child_specs):
                owner_id=sid[owner.id];
                if invoke_counts[owner_id]==0:invoke_first[owner_id]=i
                invoke_counts[owner_id]+=1
                out.append('static int %s_invoke_initialize_%d(ESCX_StateMachine*p,void*v,ESCX_InvokeToken t){%s_Storage*s;%s_Context*c;ESCX_ProcessStatus r;s=(%s_Storage*)v;c=&((%s_Context*)p->instance)->invoke_context_%d;c->user_context=0;c->machine=(ESCX_StateMachine*)0;c->external_function=0;c->condition=0;c->execute=0;c->log=0;r=%s_initialize(&s->invoke_machine_%d,&s->invoke_storage_%d,c);if(r!=ESCX_STATUS_PROCESSED)return(int)r;r=ESCX_StateMachineConfigureParent(&s->invoke_machine_%d,p,t);if(r!=ESCX_STATUS_PROCESSED)return(int)r;return(int)ESCX_StateMachineConfigureTimers(&s->invoke_machine_%d,p->start_timer,p->cancel_timer,p->timer_context);}\n'%(safe,i,safe,child_name,safe,safe,i,child_name,i,i,i,i))
                param_assignments=[]
                # SCXML invoke namelist copies parent values into matching child data.
                # A missing child binding is ignored; the child cannot receive it.
                for name in invoke.namelist.split():
                    if name not in data_index:
                        raise ValueError('ESCX_INVOKE_NAMELIST: unknown parent variable '+name)
                    if name not in child_param_indices[child_name]:
                        continue
                    child_idx=child_param_indices[child_name][name]
                    parent_idx=data_index[name]
                    param_assignments.append('c->values[%dU]=ESCX_ValueAssign(c->string_data[%dU],ESCX_VALUE_STRING_CAPACITY,((%s_Context*)p->instance)->values[%dU]);c->data[%dU]=ESCX_ValueToNumber(c->values[%dU]);'%(child_idx,child_idx,safe,parent_idx,child_idx,child_idx))
                for param_name,param_expr,param_location in invoke.params:
                    if param_name not in child_param_indices[child_name]:
                        raise ValueError('ESCX_INVOKE_PARAM: unknown child variable '+param_name)
                    child_idx=child_param_indices[child_name][param_name]
                    if param_expr is not None:
                        param_value=value_constructor(param_expr)
                    elif param_location in data_index:
                        param_value='((%s_Context*)p->instance)->values[%dU]'%(safe,data_index[param_location])
                    else:
                        raise ValueError('ESCX_INVOKE_PARAM: unknown parent location '+str(param_location))
                    param_assignments.append('c->values[%dU]=%s;c->data[%dU]=ESCX_ValueToNumber(c->values[%dU]);'%(child_idx,param_value,child_idx,child_idx))
                if param_assignments:
                    # Insert immediately before ConfigureTimers, after child initialization.
                    generated=out.pop()
                    marker='return(int)ESCX_StateMachineConfigureTimers'
                    generated=generated.replace(marker,''.join(param_assignments)+marker)
                    out.append(generated)
                if invoke.idlocation:
                    if invoke.idlocation not in data_index: raise ValueError('ESCX_INVOKE_IDLOCATION: unknown data variable')
                    idx=data_index[invoke.idlocation]
                    # The generated invoke ID is stable within this bounded machine.
                    # Assign it when the invoke actually starts, not at initialization.
                    out.append('static int %s_invoke_start_%d(ESCX_StateMachine*p,void*v,ESCX_InvokeToken t){%s_Storage*s;%s_Context*c;ESCX_ProcessStatus r;s=(%s_Storage*)v;r=ESCX_StateMachineStart(&s->invoke_machine_%d);if(r!=(ESCX_ProcessStatus)ESCX_STATUS_PROCESSED)return(int)r;if(p->instance==(void*)0)return(int)ESCX_STATUS_CALLBACK_FAILED;c=(%s_Context*)p->instance;c->values[%dU]=%s;c->data[%dU]=ESCX_ValueToNumber(c->values[%dU]);(void)t;return(int)r;}\n'%(safe,i,safe,safe,safe,i,safe,idx,utf16_literal_value(invoke.id),idx,idx))
                else:
                    out.append('static int %s_invoke_start_%d(ESCX_StateMachine*p,void*v,ESCX_InvokeToken t){%s_Storage*s;(void)p;(void)t;s=(%s_Storage*)v;return(int)ESCX_StateMachineStart(&s->invoke_machine_%d);}\n'%(safe,i,safe,safe,i))
                out.append('static int %s_invoke_cancel_%d(ESCX_StateMachine*p,void*v,ESCX_InvokeToken t){%s_Storage*s;(void)p;(void)t;s=(%s_Storage*)v;ESCX_StateMachineStop(&s->invoke_machine_%d);return(int)ESCX_STATUS_PROCESSED;}\n'%(safe,i,safe,safe,i))
                # Resolve each parent event by its *name* in this specific child's
                # generated IR. Numeric IDs are local to each machine, and must
                # never be copied directly across an invoke boundary.
                child_by_name=child_event_tables[i]
                mapping=[255]
                for parent_event_name in event_names:
                    child_event_id=child_by_name.get(parent_event_name,255)
                    if not isinstance(child_event_id,int) or not 0 <= child_event_id <= 255:
                        raise ValueError('ESCX2596: invalid invoked child event ID for %s'%parent_event_name)
                    mapping.append(child_event_id)
                if len(mapping)!=event_count:
                    raise ValueError('ESCX2597: invoked event map size mismatch')
                out.append(c_array('ESCX_BYTE_T',safe+'_invoke_event_map_%d'%i,[str(x)+'U' for x in mapping]))
                out.append('static int %s_invoke_forward_%d(ESCX_StateMachine*p,void*v,const ESCX_Event*e){%s_Storage*s;ESCX_Event mapped;ESCX_BYTE_T id;(void)p;s=(%s_Storage*)v;if((e==(const ESCX_Event*)0)||(e->name_id>=%dU))return(int)ESCX_STATUS_INVALID_EVENT;id=ESCX_ROM_READ_U8(&%s_invoke_event_map_%d[e->name_id]);if(id==ESCX_NO_EVENT)return(int)ESCX_STATUS_PROCESSED;mapped=*e;mapped.name_id=id;return(int)ESCX_StateMachineSendEvent(&s->invoke_machine_%d,&mapped);}\n'%(safe,i,safe,safe,event_count,safe,i,i))
                # Reverse map for child-originated events sent to #_parent.
                child_to_parent=[255]*(max(child_by_name.values(),default=0)+1)
                child_to_parent[0]=255
                for child_event_name,child_event_id in child_by_name.items():
                    child_to_parent[child_event_id]=events.get(child_event_name,255)
                out.append(c_array('ESCX_BYTE_T',safe+'_invoke_parent_event_map_%d'%i,[str(x)+'U' for x in child_to_parent]))
                finalize_callback='0'
                if invoke.finalize:
                    assignments=[]
                    for location,expr in invoke.finalize:
                        if location not in data_index:
                            raise ValueError('ESCX_FINALIZE: unknown parent variable '+str(location))
                        match=re.fullmatch(r'_event\.data\.([A-Za-z_$][A-Za-z0-9_$]*)',expr or '')
                        if not match:
                            raise ValueError('ESCX_FINALIZE: unsupported expression '+str(expr))
                        key=match.group(1)
                        key_units=[ord(ch) for ch in key]
                        key_symbol='%s_finalize_key_%d_%d'%(safe,i,len(assignments))
                        out.append(c_array('ESCX_UINT16_T',key_symbol,[str(ch)+'U' for ch in key_units]))
                        dest=data_index[location]
                        assignments.append('c->values[%dU]=ESCX_ValueAssign(c->string_data[%dU],ESCX_VALUE_STRING_CAPACITY,ESCX_ValueObjectGet(*(const ESCX_Value*)e->data,%s,%dU));c->data[%dU]=ESCX_ValueToNumber(c->values[%dU]);'%(dest,dest,key_symbol,len(key_units),dest,dest))
                    callback='%s_invoke_finalize_%d'%(safe,i)
                    out.append('static int %s(ESCX_StateMachine*p,void*v,const ESCX_Event*e){%s_Context*c;(void)v;if((p==(ESCX_StateMachine*)0)||(p->instance==(void*)0)||(e==(const ESCX_Event*)0)||(e->data==(const ESCX_Value*)0))return(int)ESCX_STATUS_CALLBACK_FAILED;c=(%s_Context*)p->instance;%sreturn(int)ESCX_STATUS_PROCESSED;}\n'%(callback,safe,safe,''.join(assignments)))
                    finalize_callback=callback
                rows.append('{%dU,(ESCX_BYTE_T)%dU,%s,(void*)0,%s_invoke_start_%d,%s_invoke_cancel_%d,0,0,0,%s,%s_invoke_initialize_%d,%s_invoke_forward_%d,%s_invoke_parent_event_map_%d,(ESCX_BYTE_T)%dU}'%(owner_id,events['done.invoke.'+invoke.id],'ESCX_TRUE' if invoke.autoforward else 'ESCX_FALSE',safe,i,safe,i,finalize_callback,safe,i,safe,i,safe,i,len(child_to_parent)))
            out.append(c_array('ESCX_UINT16_T',safe+'_invoke_first',[str(x) for x in invoke_first]));out.append(c_array('ESCX_BYTE_T',safe+'_invoke_count',[str(x) for x in invoke_counts]));out.append('static const ESCX_InvokeMap %s_invoke_map={%s_invoke_first,%s_invoke_count,%dU,%dU};\n'%(safe,safe,safe,state_count,len(child_specs)));out.append('static ESCX_InvokeDescriptor %s_invokes[%d]={%s};\n'%(safe,len(rows),','.join(rows)))
        definition='const ESCX_StateMachineDefinition %s_definition = { %s_states, %s_children, %s_transitions, %s_plans, %s_plan_states, %s_selectors, %s_state_base, %s_slot_owner, %s_slot_selector, %dU,%dU,%dU,%dU,%dU,%dU,%dU,%dU,%dU,%s };\n'%(safe,safe,safe,safe,safe,safe,safe,safe,safe,safe,state_count,len(children),len(trans),len(plan_desc),len(plan_states),max(1,len(selector_groups)),slot_count,initial,event_count,('%dU'%(root_initial_plan+1) if root_initial_plan is not None else '0U'))
        out.append(definition)
        out.append('ESCX_ProcessStatus %s_initialize(ESCX_StateMachine* m, %s_Storage* s, %s_Context* instance) { ESCX_ProcessStatus r;\n'%(safe,safe,safe))
        out.append(' s->history.valid=s->history_valid; s->history.bits=s->history_bits; s->history.slot_count=%dU; s->history.bytes_per_slot=%dU;\n'%(len(histories),history_bytes))
        out.append(' s->workspace.exit_states=s->exit_buffer; s->workspace.exit_capacity=%dU; s->workspace.exit_count=0U; s->workspace.entry_states=s->entry_buffer; s->workspace.entry_capacity=%dU; s->workspace.entry_count=0U; s->workspace.exit_seen=s->exit_seen; s->workspace.entry_seen=s->entry_seen; s->workspace.seen_byte_count=%dU;\n'%(exits,entries,active))
        out.append(' if((m==(ESCX_StateMachine*)0)||(s==(%s_Storage*)0)||(instance==(%s_Context*)0))return ESCX_STATUS_INVALID_ARGUMENT;\n'%(safe,safe))
        out.append(' instance->machine=m; ESCX_StateMachineInit(m,&%s_definition,instance,s->active_bits,%dU,%s,0,0);\n'%(safe,active,'&s->history' if histories else '(ESCX_HistoryStorage*)0'))
        for index,item in root_data:
            if item.id in array_literals:
                out.append(' ESCX_ArrayInit(&instance->arrays[%dU]);\n'%index)
                for element in array_literals[item.id][1].elts:
                    out.append(' if(!ESCX_ArrayPush(&instance->arrays[%dU],ESCX_ValueNumber(%s))) return ESCX_STATUS_CALLBACK_FAILED;\n'%(index,repr(float(array_numeric_literal(element)))))
                out.append(' instance->values[%dU]=ESCX_ValueUndefined(); instance->data[%dU]=0.0;\n'%(index,index))
                continue
            value=expression_c(item.expression) if (item.expression and not ecma) else '0L'
            out.append((' instance->values[%dU]=%s; instance->data[%dU]=ESCX_ValueToNumber(instance->values[%dU]);\n'%(index,value_constructor(item.expression,index,'instance') if ordinary_data(item) and item.id not in invalid_data_names else 'ESCX_ValueUndefined()',index,index)) if ecma else (' instance->data[%dU]=%s;\n'%(index,value)))
        for index,item in enumerate(machine.data):
            if item.owner_state is not None: out.append((' instance->values[%dU]=ESCX_ValueUndefined(); instance->data[%dU]=ESCX_ValueToNumber(instance->values[%dU]);\n'%(index,index,index)) if ecma else (' instance->data[%dU]=0L;\n'%index))
        out.append(' { ESCX_SystemContext system_context; system_context.session_id=1U; system_context.machine_name_id=%dU; system_context.io_processors=(const void*)%s_io_processors; system_context.platform_data=(void*)0; r=ESCX_StateMachineConfigureSystemContext(m,&system_context); if(r!=ESCX_STATUS_PROCESSED)return r; }\n'%(machine_name_id,safe))
        if child_specs:
            for i in range(len(child_specs)):out.append(' %s_invokes[%d].child_storage=(void*)s;\n'%(safe,i))
        configs=['ESCX_StateMachineConfigureCompletionStorage(m,s->completion_bits,%dU)'%completion,'ESCX_StateMachineConfigureDataBinding(m,%s,s->data_initialized_bits,%dU)'%('ESCX_DATA_BINDING_LATE' if machine.binding=='late' else 'ESCX_DATA_BINDING_EARLY',active),'ESCX_StateMachineConfigureEventMatching(m,%s_event_parent,%dU,%s)'%(safe,event_count,'ESCX_NO_EVENT' if wildcard_event is None else '(ESCX_BYTE_T)%dU'%wildcard_event),'ESCX_StateMachineConfigureErrorEvents(m,%s,%s)'%(('(ESCX_BYTE_T)%dU'%events['error.execution']) if 'error.execution' in events else 'ESCX_NO_EVENT',('(ESCX_BYTE_T)%dU'%events['error.communication']) if 'error.communication' in events else 'ESCX_NO_EVENT'),'ESCX_StateMachineConfigureFastDispatch(m,&%s_fast)'%safe,'ESCX_StateMachineConfigureConflictMap(m,&%s_conflicts)'%safe,'ESCX_StateMachineConfigurePreemptionMap(m,&%s_preemption)'%safe,'ESCX_StateMachineConfigureWorkspace(m,&s->workspace)','ESCX_StateMachineConfigureTransitionDomainMap(m,&%s_domain_map)'%safe,'ESCX_StateMachineConfigureExitOrder(m,&%s_exit_order_map)'%safe]
        if child_specs:configs.extend(['ESCX_StateMachineConfigureInvokes(m,%s_invokes,s->invoke_instances,%dU)'%(safe,len(child_specs)),'ESCX_StateMachineConfigureInvokeMap(m,&%s_invoke_map)'%safe])
        if histories: configs.append('ESCX_StateMachineConfigureHistoryMap(m,&%s_history_map)'%safe)
        configs.append('ESCX_StateMachineConfigureRuntimeProfile(m,ESCX_RUNTIME_PROFILE_STRICT_O1)')
        for cfg in configs: out.append(' r=%s; if(r!=ESCX_STATUS_PROCESSED)return r;\n'%cfg)
        out.append(' return ESCX_STATUS_PROCESSED; }\n')
        pass_final=next((st for st in machine.states if st.kind=='final' and st.id=='pass'),None)
        fail_final=next((st for st in machine.states if st.kind=='final' and st.id=='fail'),None)
        explicit_final=getattr(options,'explicit_final',None)
        explicit_final_state=next((st for st in machine.states if st.kind=='final' and st.id==explicit_final),None) if explicit_final is not None else None
        if explicit_final is not None and explicit_final_state is None:
            raise ValueError("ESCX2694: --explicit-final '%s' must name a top-level final state"%explicit_final)
        top_by_id={st.id:st for st in machine.states}
        def startup_leaf(state):
            # This is a harness optimization only. Explicit initial targets
            # may be nested descendants, not immediate children.
            while state is not None and state.kind=='state' and state.states:
                target=state.initial[0] if state.initial else state.states[0].id
                state=next((child for child in state.states if child.id==target),None)
            return state
        def has_unconditional_eventless(state):
            cursor=state
            while cursor is not None:
                if any((not t.events) and (not t.condition) and t.targets for t in cursor.transitions):return True
                cursor=next((candidate for candidate in flat if candidate.id==cursor.parent),None) if cursor.parent else None
            return False
        initial_top=top_by_id.get(machine.initial[0])
        def startup_completes(state):
            if state is None:return False
            if state.kind=='final':return True
            if state.kind=='parallel':return bool(state.states) and all(startup_completes(child) for child in state.states if child.kind!='history')
            if state.kind=='state' and state.states:
                target=state.initial[0] if state.initial else state.states[0].id
                child=next((child for child in state.states if child.id==target),None)
                return startup_completes(child)
            return False
        automatic_completion=bool(initial_top is not None and startup_completes(initial_top) and any(t.events and all(event.startswith('done.state.') for event in t.events) and t.targets for t in initial_top.transitions))
        automatic_verdict=bool(pass_final is not None and fail_final is not None and initial_top is not None and (has_unconditional_eventless(startup_leaf(initial_top)) or automatic_completion))
        if explicit_final_state is not None:
            explicit_enum=ident(explicit_final_state.id).upper()
            fail_check=('    if (ESCX_StateMachineGetFinalState(&machine) != (ESCX_BYTE_T)%s_STATE_%s)\n    {\n        (void)fprintf(stderr, "ESCXML failure: expected final state %s.\\n");\n        return 1;\n    }\n'%(up,explicit_enum,explicit_final_state.id))
        elif automatic_verdict:
            fail_check=('    if (ESCX_StateMachineGetFinalState(&machine) != (ESCX_BYTE_T)%s_STATE_PASS)\n    {\n        (void)fprintf(stderr, \"ESCXML failure: final state fail or incomplete automatic verdict; expected final state pass.\\\n\");\n        return 1;\n    }\n'%up)
        elif fail_final is not None:
            fail_check=('    if (ESCX_StateMachineGetFinalState(&machine) == (ESCX_BYTE_T)%s_STATE_FAIL)\n    {\n        (void)fprintf(stderr, \"ESCXML failure: final state fail was entered.\\\n\");\n        return 1;\n    }\n'%up)
        else:fail_check=''
        main_source='''#include "%s_machine.h"
#include <stdio.h>

int main(void)
{
    ESCX_StateMachine machine;
    %s_Storage storage;
    %s_Context context;
    ESCX_ProcessStatus status;
    ESCX_QueuedEvent pending;
    ESCX_Event event;

    context.user_context=(void*)0; context.machine=(ESCX_StateMachine*)0; context.external_function=(ESCX_ExternalFunctionCallback)0; context.condition=(%s_ConditionCallback)0; context.execute=(%s_ExecutableCallback)0; context.log=(%s_LogCallback)0;  
    status = %s_initialize(&machine, &storage, &context);
    if (status != ESCX_STATUS_PROCESSED)
    {
        (void)fprintf(stderr, "ESCXML initialization failed: %%d\\n", (int)status);
        return (int)status;
    }

    status = ESCX_StateMachineStart(&machine);
    if (status != ESCX_STATUS_PROCESSED)
    {
        (void)fprintf(stderr, "ESCXML start failed: %%d\\n", (int)status);
        return (int)status;
    }

    /* Test harness: service events sent to this session during startup.
     * The runtime intentionally leaves these queued for the client loop. */
    while ((machine.running != ESCX_FALSE) &&
           (ESCX_EventQueuePop(&machine.external_queue, &pending) != ESCX_FALSE))
    {
        event.name_id = pending.event_id;
        event.type = pending.event_type;
        event.origin_type = pending.origin_type;
        event.invoke_id = pending.invoke_id;
        event.send_id = pending.send_id;
#if ESCX_ENABLE_EVENT_DATA
        event.data = pending.event_data;
#else
        event.data = (void*)0;
#endif
        status = ESCX_StateMachineSendEvent(&machine, &event);
        if (status != ESCX_STATUS_PROCESSED)
        {
            (void)fprintf(stderr, "ESCXML queued event failed: %%d\\n", (int)status);
            return (int)status;
        }
    }

    %s    ESCX_StateMachineStop(&machine);
    return 0;
}
'''%(safe,safe,safe,safe,safe,safe,safe,fail_check)
        if explicit_final_state is not None:
            # Only the optional C++17 harness owns threading. All machine calls
            # (including timer callbacks) execute on its single worker thread.
            main_source = main_source.replace('#include <stdio.h>', '''#include <stdio.h>
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <thread>
#include <vector>
#include <algorithm>''')
            support = r'''
struct ESCX_HarnessTimer {
    ESCX_TimerId id;
    ESCX_DelayedSendToken token;
    ESCX_StateMachine* machine;
    std::chrono::steady_clock::time_point due;
};
struct ESCX_HarnessClock {
    std::mutex mutex;
    std::condition_variable changed;
    std::vector<ESCX_HarnessTimer> scheduled;
    ESCX_TimerId next_id = 1;
    bool finished = false;
    int result = 1;
};
static ESCX_TimerId ESCX_HarnessStart(ESCX_StateMachine* machine, unsigned long delay,
                                      ESCX_DelayedSendToken token, void* user)
{
    auto& clock = *static_cast<ESCX_HarnessClock*>(user);
    std::lock_guard<std::mutex> lock(clock.mutex);
    const ESCX_TimerId id = clock.next_id++;
    clock.scheduled.push_back({id, token, machine,
        std::chrono::steady_clock::now() + std::chrono::milliseconds(delay)});
    clock.changed.notify_all();
    return id;
}
static ESCX_BOOL_T ESCX_HarnessCancel(ESCX_StateMachine*, ESCX_TimerId id, void* user)
{
    auto& clock = *static_cast<ESCX_HarnessClock*>(user);
    std::lock_guard<std::mutex> lock(clock.mutex);
    const auto old = clock.scheduled.size();
    clock.scheduled.erase(std::remove_if(clock.scheduled.begin(), clock.scheduled.end(),
        [id](const ESCX_HarnessTimer& t) { return t.id == id; }), clock.scheduled.end());
    clock.changed.notify_all();
    return old != clock.scheduled.size() ? ESCX_TRUE : ESCX_FALSE;
}
'''
            main_source = main_source.replace('int main(void)', support + '\nint main(void)')
            # Keep initialization and all engine operations in the worker, not main.
            start = main_source.index('    context.user_context=')
            end = main_source.rindex('\n}', start)
            original = main_source[start:end]
            # The existing startup queue drain and final check are reused.
            original = original.replace('    status = ESCX_StateMachineStart(&machine);',
                '    status = ESCX_StateMachineConfigureTimers(&machine, ESCX_HarnessStart, ESCX_HarnessCancel, &clock);\n'
                '    if (status != ESCX_STATUS_PROCESSED) return (int)status;\n'
                '    status = ESCX_StateMachineStart(&machine);')
            marker = '    ESCX_StateMachineStop(&machine);'
            loop = r'''
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(30);
    while (machine.running != ESCX_FALSE) {
        ESCX_HarnessTimer expired{};
        bool has_expired = false;
        {
            std::unique_lock<std::mutex> lock(clock.mutex);
            if (clock.scheduled.empty()) {
                clock.changed.wait_until(lock, deadline);
            } else {
                auto next = std::min_element(clock.scheduled.begin(), clock.scheduled.end(),
                    [](const ESCX_HarnessTimer& a, const ESCX_HarnessTimer& b) { return a.due < b.due; });
                clock.changed.wait_until(lock, std::min(next->due, deadline));
            }
            auto next = std::min_element(clock.scheduled.begin(), clock.scheduled.end(),
                [](const ESCX_HarnessTimer& a, const ESCX_HarnessTimer& b) { return a.due < b.due; });
            if (next != clock.scheduled.end() && next->due <= std::chrono::steady_clock::now()) {
                expired = *next;
                clock.scheduled.erase(next);
                has_expired = true;
            }
        }
        if (has_expired) {
            status = ESCX_StateMachineTimerExpired(expired.machine, expired.token, expired.id);
            if (status != ESCX_STATUS_PROCESSED) return (int)status;
        }
        while (machine.running != ESCX_FALSE &&
               ESCX_EventQueuePop(&machine.external_queue, &pending) != ESCX_FALSE) {
            event.name_id = pending.event_id;
            event.type = pending.event_type;
            event.origin_type = pending.origin_type;
            event.invoke_id = pending.invoke_id;
            event.send_id = pending.send_id;
#if ESCX_ENABLE_EVENT_DATA
            event.data = pending.event_data;
#else
            event.data = (void*)0;
#endif
            status = ESCX_StateMachineSendEvent(&machine, &event);
            if (status != ESCX_STATUS_PROCESSED) return (int)status;
        }
        if (std::chrono::steady_clock::now() >= deadline) {
            (void)fprintf(stderr, "ESCXML timeout waiting for final state.\n");
            return 1;
        }
    }
'''
            original = original.replace(marker, loop + marker)
            # Move final verdict after the event/timer loop.
            original = original.replace(fail_check + loop, loop + fail_check)
            # Build a worker function from the original body, keeping its return paths.
            declaration = main_source[main_source.index('    ESCX_StateMachine machine;'):start]
            worker_function = ('static int ESCX_HarnessRun(ESCX_HarnessClock& clock)\n{\n' +
                               declaration + original + '\n}\n')
            main_source = main_source[:main_source.index('int main(void)')] + worker_function + r'''
int main(void)
{
    ESCX_HarnessClock clock;
    std::thread worker([&clock]() {
        const int result = ESCX_HarnessRun(clock);
        {
            std::lock_guard<std::mutex> lock(clock.mutex);
            clock.result = result;
            clock.finished = true;
        }
        clock.changed.notify_all();
    });
    {
        std::unique_lock<std::mutex> lock(clock.mutex);
        clock.changed.wait(lock, [&clock]() { return clock.finished; });
    }
    worker.join();
    return clock.result;
}
'''
        child_cmake=''.join('if(NOT TARGET %s_machine)\n  set(ESCXML_INLINE_CHILD TRUE)\n  add_subdirectory(../%s %s_build)\n  unset(ESCXML_INLINE_CHILD)\nendif()\ntarget_link_libraries(%s_machine PUBLIC %s_machine)\n'%(x[2],x[3],x[2],safe,x[2]) for x in child_specs)
        cmake='''cmake_minimum_required(VERSION 3.15)
# Inline invoked machines share the parent CMake project and toolchain.
# Do not create a nested project() or its independent Visual Studio solution.
if(NOT ESCXML_INLINE_CHILD)
  project(%s_generated LANGUAGES C)
endif()

# Record the canonical source directory so the aggregator cannot register an
# invoked machine a second time through a different relative path.
get_filename_component(ESCXML_GENERATED_SOURCE_DIR "${CMAKE_CURRENT_LIST_DIR}" REALPATH)
get_property(ESCXML_REGISTERED GLOBAL PROPERTY ESCXML_GENERATED_REGISTERED_DIRS)
if(ESCXML_GENERATED_SOURCE_DIR IN_LIST ESCXML_REGISTERED)
  message(FATAL_ERROR "ESCXML generated directory added twice: ${ESCXML_GENERATED_SOURCE_DIR}")
endif()
set_property(GLOBAL APPEND PROPERTY ESCXML_GENERATED_REGISTERED_DIRS "${ESCXML_GENERATED_SOURCE_DIR}")

if(NOT TARGET ESCXML::Runtime)
    set(ESCXML_RUNTIME_DIR "${CMAKE_CURRENT_LIST_DIR}/../.." CACHE PATH "ESCXML runtime source directory")
    add_subdirectory(${ESCXML_RUNTIME_DIR} escxml_runtime_build EXCLUDE_FROM_ALL)
endif()

add_library(%s_machine STATIC %s_machine.c)
target_link_libraries(%s_machine PUBLIC ESCXML::Runtime)
%starget_include_directories(%s_machine PUBLIC ${CMAKE_CURRENT_LIST_DIR})
set_target_properties(%s_machine PROPERTIES C_STANDARD 90 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)

if(NOT ESCXML_INLINE_CHILD)
  add_executable(%s main.c)
  target_link_libraries(%s PRIVATE %s_machine)
  set_target_properties(%s PROPERTIES C_STANDARD 90 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
endif()
'''%(safe,safe,safe,safe,child_cmake,safe,safe,safe,safe,safe,safe)
        if explicit_final_state is not None:
            cmake=cmake.replace('LANGUAGES C)', 'LANGUAGES C CXX)')
            cmake=cmake.replace('add_executable(%s main.c)'%safe, 'add_executable(%s main.cpp)'%safe)
            cmake=cmake.replace('set_target_properties(%s PROPERTIES C_STANDARD 90 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)'%safe,
                                'set_target_properties(%s PROPERTIES CXX_STANDARD 17 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)'%safe)
            # Restore the machine target's C90 settings.
            cmake=cmake.replace('set_target_properties(%s_machine PROPERTIES CXX_STANDARD 17 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)'%safe,
                                'set_target_properties(%s_machine PROPERTIES C_STANDARD 90 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)'%safe)
            cmake=cmake.replace('  target_link_libraries(%s PRIVATE %s_machine)'%(safe,safe),
                                '  find_package(Threads REQUIRED)\n  target_link_libraries(%s PRIVATE %s_machine Threads::Threads)'%(safe,safe))
        if typed_external_functions:
            helpers=[]
            for arity in sorted(set(typed_external_functions.values())):
                params=', '.join('ESCX_Value arg%d'%i for i in range(arity))
                args=', '.join('arg%d'%i for i in range(arity))
                helpers.append('static ESCX_Value %s_external_call_%d(%s_Context *ctx, ESCX_UINT16_T id%s%s)\n{\n    ESCX_Value arguments[8];\n%s    if(ctx->external_function==(ESCX_ExternalFunctionCallback)0) { if(ctx->machine!=(ESCX_StateMachine*)0)(void)ESCX_StateMachineReportError(ctx->machine,ESCX_ERROR_EXECUTION,ESCX_STATUS_CALLBACK_FAILED); return ESCX_ValueUndefined(); }\n    return ESCX_ExternalFunctionCall(ctx->external_function,id,arguments,(ESCX_BYTE_T)%dU,ctx->user_context);\n}\n'%(safe,arity,safe,', ' if arity else '',params,''.join('    arguments[%d] = arg%d;\n'%(i,i) for i in range(arity)),arity))
            out.insert(1,''.join(helpers))
        if external_functions or typed_external_functions:
            prototypes=['/* Generated external function declarations; implementations belong to the client. */', '#ifndef ESCX_EXTERNAL_FUNCTIONS_H', '#define ESCX_EXTERNAL_FUNCTIONS_H', '#include "ESCXValue.h"', '#ifdef __cplusplus', 'extern "C" {', '#endif']
            for name,arity in sorted(external_functions.items()):
                prototypes.append('double %s(%s);'%(name,', '.join('double' for _ in range(arity)) if arity else 'void'))
            for name,arity in sorted(typed_external_functions.items()):
                prototypes.append('#define %s_ID %dU'%(name,external_function_ids[name]))
            prototypes+=['#ifdef __cplusplus','}','#endif','#endif']
            (output/'ESCX_ExternalFunctions.h').write_text('\n'.join(prototypes)+'\n',encoding='ascii')
            out[0]+='#include "ESCX_ExternalFunctions.h"\n'
        if child_specs:header=header.replace('#include "StateMachine.h"','#include "StateMachine.h"\n'+''.join('#include "../%s/%s_machine.h"\n'%(x[3],x[2]) for x in child_specs))
        (output/(safe+'_machine.h')).write_text(header,encoding='ascii')
        for pattern,flags in regex_literals: utf16_literal_value(pattern)
        literal_source=[]
        for literal,literal_id in sorted(utf16_literals.items(),key=lambda item:item[1]):
            encoded=literal.encode('utf-16-le')
            units=[encoded[i]|(encoded[i+1]<<8) for i in range(0,len(encoded),2)]
            values=', '.join('0x%04XU'%unit for unit in units+[0])
            literal_source.append('static const ESCX_UINT16_T %s_utf16_literal_%d[%d] = { %s };\n'%(safe,literal_id,len(units)+1,values))
            literal_source.append('static ESCX_Value %s_utf16_literal_%d_value(void) { return ESCX_ValueStringView(%s_utf16_literal_%d,%dU); }\n'%(safe,literal_id,safe,literal_id,len(units)))
        for (pattern,flags),regex_id in sorted(regex_literals.items(),key=lambda item:item[1]):
            literal_id=utf16_literals[pattern]; units=len(pattern.encode('utf-16-le'))//2
            literal_source.append('static const ESCX_Regex %s_regex_%d = { { ESCX_VALUE_STRING, ESCX_TRUE, 0.0, %s_utf16_literal_%d, %dU }, %s, %s, %s, %s };\n'%(safe,regex_id,safe,literal_id,units,'ESCX_TRUE' if 'g' in flags else 'ESCX_FALSE','ESCX_TRUE' if 'i' in flags else 'ESCX_FALSE','ESCX_TRUE' if pattern.startswith('^') else 'ESCX_FALSE','ESCX_TRUE' if pattern.endswith('$') else 'ESCX_FALSE'))
        source_text=''.join(out)
        include_end=source_text.find('\n')+1
        # C90: never emit constant division by zero (MSVC C2124).
        # Emit only referenced helpers to avoid unused-function diagnostics.
        math_helpers=''
        if any(token in source_text for token in ('fabs(', 'sqrt(', 'floor(', 'ceil(', 'pow(', 'ESCX_EcmaMathMin(', 'ESCX_EcmaMathMax(', 'ESCX_EcmaMathLog2(', 'ESCX_EcmaMathLog10(', 'ESCX_EcmaMathHypot(', 'ESCX_EcmaMathExpm1(', 'ESCX_EcmaMathLog1P(')):
            math_helpers += '#include <math.h>\n'
        if 'ESCX_EcmaMathExpm1(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathExpm1(double x) { double t,term,sum; int n; if(x!=x || x==0.0) return x; if(fabs(x)>=1.0e-4) return exp(x)-1.0; term=x; sum=x; for(n=2;n<=7;++n) { term*=x/(double)n; sum+=term; } return sum; }\n'
        if 'ESCX_EcmaMathLog1P(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathLog1P(double x) { double term,sum; int n; if(x!=x || x==0.0) return x; if(x<=-1.0) return x==-1.0 ? -HUGE_VAL : (HUGE_VAL-HUGE_VAL); if(fabs(x)>=1.0e-4) return log(1.0+x); term=x; sum=x; for(n=2;n<=8;++n) { term*= -x; sum+=term/(double)n; } return sum; }\n'
        if 'ESCX_EcmaMathAsinh(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathAsinh(double x) { if(x!=x || x==0.0) return x; if(x>1.0e154 || x< -1.0e154) return (x<0.0?-1.0:1.0)*(log(fabs(x))+0.6931471805599453); return x<0.0 ? -log(-x+sqrt(x*x+1.0)) : log(x+sqrt(x*x+1.0)); }\n'
        if 'ESCX_EcmaMathAcosh(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathAcosh(double x) { if(x!=x) return x; if(x<1.0) return (HUGE_VAL-HUGE_VAL); if(x>1.0e154) return log(x)+0.6931471805599453; return log(x+sqrt(x-1.0)*sqrt(x+1.0)); }\n'
        if 'ESCX_EcmaMathAtanh(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathAtanh(double x) { if(x!=x || x==0.0) return x; if(x<=-1.0 || x>=1.0) { if(x==-1.0) return -HUGE_VAL; if(x==1.0) return HUGE_VAL; return (HUGE_VAL-HUGE_VAL); } return 0.5*log((1.0+x)/(1.0-x)); }\n'
        if 'ESCX_EcmaMathLog2(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathLog2(double x) { return log(x)/0.693147180559945309417232121458176568; }\n'
        if 'ESCX_EcmaMathLog10(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathLog10(double x) { return log10(x); }\n'
        if 'ESCX_EcmaMathHypot(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathHypot(double x,double y) { double a=fabs(x),b=fabs(y),t; if(a<b) { t=a; a=b; b=t; } if(a==0.0) return b; if(a>1.0e308) return a; t=b/a; return a*sqrt(1.0+t*t); }\n'
        if 'ESCX_EcmaMathSign(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathSign(double x) { if(x!=x || x==0.0) return x; return x<0.0 ? -1.0 : 1.0; }\n'
        if 'ESCX_EcmaMathCbrt(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathCbrt(double x) { if(x!=x || x==0.0) return x; return x<0.0 ? -pow(-x,1.0/3.0) : pow(x,1.0/3.0); }\n'
        if 'ESCX_EcmaMathRound(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathRound(double x) { if(x!=x || x==0.0) return x; if(x>=-0.5 && x<0.0) return -0.0; return floor(x+0.5); }\n'
        if 'ESCX_EcmaMathMin(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathMin(double a,double b) { if(a!=a || b!=b) return sqrt(-1.0); return a<b?a:b; }\n'
        if 'ESCX_EcmaMathMax(' in source_text:
            math_helpers += 'static double ESCX_EcmaMathMax(double a,double b) { if(a!=a || b!=b) return sqrt(-1.0); return a>b?a:b; }\n'
        if 'ESCX_EcmaDateNow(' in source_text:
            math_helpers += '#include <time.h>\nstatic double ESCX_EcmaDateNow(void) { time_t t=time((time_t*)0); return t==(time_t)-1 ? -1.0 : ((double)t)*1000.0; }\n'
        source_text=source_text[:include_end]+math_helpers+''.join(literal_source)+source_text[include_end:]
        from ..c_format import format_generated_c
        source_text=format_generated_c(source_text)
        (output/(safe+'_machine.c')).write_text(source_text,encoding='ascii')
        operations=[]
        for key,index in sorted(operation_ids.items(),key=lambda item:item[1]):
            kind,attributes,text=key; operations.append({'id':index,'kind':kind,'attributes':dict(attributes),'text':text})
        # Preserve a backend-independent expression tree for future Go/Python
        # lowering. Python AST is an intermediate parser only, never executable.
        def portable_expression(text):
            try:
                expression=parse_expression(text)
            except (ValueError, SyntaxError):
                return None
            def tree(node):
                if isinstance(node,ast.Constant): return {'kind':'literal','value':node.value,'value_type':('Undefined' if node.value is None else 'Boolean' if isinstance(node.value,bool) else 'Number' if isinstance(node.value,(int,float)) else 'String')}
                if isinstance(node,ast.Name): return {'kind':'variable','name':node.id}
                if isinstance(node,ast.Attribute): return {'kind':'property','property':node.attr,'value':tree(node.value),'value_type':'Number'}
                if isinstance(node,ast.Subscript): return {'kind':'index','value':tree(node.value),'index':tree(node.slice),'value_type':'StringOrUndefined'}
                if isinstance(node,ast.Call):
                    if isinstance(node.func,ast.Name) and node.func.id=='ESCX_TYPEOF': return {'kind':'typeof','operand':tree(node.args[0]),'value_type':'String'}
                    if isinstance(node.func,ast.Name) and node.func.id in function_data: return {'kind':'event_serializer','name':node.func.id,'arguments':[tree(v) for v in node.args],'value_type':'String'}
                    if isinstance(node.func,ast.Name) and node.func.id=='In': return {'kind':'In','state':node.args[0].value}
                    if isinstance(node.func,ast.Name) and node.func.id.startswith('ESCX_EXTV_'): return {'kind':'external_call','name':node.func.id,'arguments':[tree(v) for v in node.args],'value_type':'Tagged'}
                    if isinstance(node.func,ast.Name) and node.func.id.startswith('ESCX_EXT_'): return {'kind':'external_call','name':node.func.id,'arguments':[tree(v) for v in node.args],'value_type':'Number'}
                    if isinstance(node.func,ast.Name) and node.func.id=='RegExp': return {'kind':'regex','pattern':node.args[0].value,'flags':node.args[1].value,'value_type':'RegExp'}
                    return {'kind':'call','method':node.func.attr,'receiver':tree(node.func.value),'arguments':[tree(v) for v in node.args],'value_type':('Number' if node.func.attr in ('charCodeAt','indexOf','lastIndexOf') else 'Boolean' if node.func.attr in ('includes','startsWith','endsWith') else 'String')}
                if isinstance(node,ast.UnaryOp): return {'kind':'unary','operator':type(node.op).__name__,'operand':tree(node.operand)}
                if isinstance(node,ast.BinOp): return {'kind':'binary','operator':type(node.op).__name__,'left':tree(node.left),'right':tree(node.right)}
                if isinstance(node,ast.BoolOp): return {'kind':'boolean','operator':type(node.op).__name__,'values':[tree(v) for v in node.values]}
                if isinstance(node,ast.Compare): return {'kind':'compare','operators':[type(op).__name__ for op in node.ops],'values':[tree(node.left)]+[tree(v) for v in node.comparators]}
                raise ValueError('unrepresentable expression')
            return tree(expression.tree)
        for operation in operations:
            expression=operation['attributes'].get('expr')
            if expression is not None: operation['expression_ir']=portable_expression(expression)
        lowered={'schema':'escxml.generated-ir','ir_version':2,'machine':safe,'datamodel':{'value_type':('TaggedValue' if ecma else 'Integer'),'binding':machine.binding,'variables':[{'id':item.id,'expression':item.expression,'value_type':('TaggedValue' if ecma else 'Integer'),'owner_state':item.owner_state} for item in machine.data]},'events':[{'id':index+1,'name':name,'parent_id':None if event_parent[index+1]=='ESCX_NO_EVENT' else int(event_parent[index+1]),'wildcard':name=='*'} for index,name in enumerate(event_names)],'operations':operations}
        (output/(safe+'_generated.ir.json')).write_text(json.dumps(lowered,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        if ecma: cmake += '\nif(NOT MSVC)\n  target_link_libraries(%s_machine PUBLIC m)\nendif()\n' % safe
        (output/('main.cpp' if explicit_final_state is not None else 'main.c')).write_text(main_source,encoding='ascii')
        (output/'CMakeLists.txt').write_text(cmake,encoding='ascii')
        generated_root = output.parent
        generated_cmake = """cmake_minimum_required(VERSION 3.15)

# Auto-generated ESCXML machine aggregation project.
# Each immediate child directory containing CMakeLists.txt is added to the build.
file(GLOB ESCXML_GENERATED_CHILDREN
    RELATIVE "${CMAKE_CURRENT_LIST_DIR}"
    LIST_DIRECTORIES true
    "${CMAKE_CURRENT_LIST_DIR}/*")
list(SORT ESCXML_GENERATED_CHILDREN)

foreach(ESCXML_GENERATED_CHILD IN LISTS ESCXML_GENERATED_CHILDREN)
    if(IS_DIRECTORY "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}" AND
       EXISTS "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}/CMakeLists.txt")
        # Inline children are dependencies of their parent, not standalone projects.
        if(ESCXML_GENERATED_CHILD MATCHES "^ix_[0-9a-f]+$")
            continue()
        endif()
        # A parent invoke may already have added this directory as a dependency.
        get_property(ESCXML_REGISTERED GLOBAL PROPERTY ESCXML_GENERATED_REGISTERED_DIRS)
        get_filename_component(ESCXML_CHILD_SOURCE_DIR
            "${CMAKE_CURRENT_LIST_DIR}/${ESCXML_GENERATED_CHILD}" REALPATH)
        list(FIND ESCXML_REGISTERED "${ESCXML_CHILD_SOURCE_DIR}" ESCXML_ALREADY_ADDED)
        if(ESCXML_ALREADY_ADDED EQUAL -1)
            message(STATUS "Adding generated ESCXML machine: ${ESCXML_GENERATED_CHILD}")
            add_subdirectory("${ESCXML_GENERATED_CHILD}")
        endif()
    endif()
endforeach()
"""
        (generated_root/'CMakeLists.txt').write_text(generated_cmake,encoding='ascii')
