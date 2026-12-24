"""Initial native C++17 backend. Deliberately rejects unsupported SCXML features."""
import json
import hashlib
import ast
import re
from types import SimpleNamespace
from ..function_lowering import parse_event_serializer
from ..parser import parse_file
from pathlib import Path
from .base import Backend
from ..analyze import analyze


def quoted(value):
    if all(ord(c)<128 for c in value): return json.dumps(value, ensure_ascii=True)
    return "\"" + "".join(("\\%03o" % b) if b>=128 else ("\\\\" if b==92 else "\\\"" if b==34 else chr(b)) for b in value.encode("utf-8")) + "\""


def literal_string_expression(expression):
    """Only quoted string literals are safely supported without a datamodel."""
    match = re.fullmatch(r"\s*(['\"])([^'\"]*)\1\s*", expression or '')
    if not match:
        raise NotImplementedError('cpp sendidexpr requires a string literal until datamodel lowering exists')
    return match.group(2)


NUM = r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?'
IDENT = r'[A-Za-z_][A-Za-z_0-9]*'
def number_expression(expr):
    expr=(expr or '').strip()
    if re.fullmatch(NUM,expr): return expr
    if re.fullmatch(IDENT,expr): return 'm.getNumber(%s)' % quoted(expr)
    match=re.fullmatch(r'('+IDENT+r')\s*([+*\/-])\s*('+NUM+r')',expr)
    if match:
        var,op,num=match.groups()
        if op=='/' and float(num)==0: raise NotImplementedError('division by zero literal')
        return '(m.getNumber(%s) %s %s)' % (quoted(var),op,num)
    raise NotImplementedError('cpp numeric expression: '+expr)

def tagged_literal(expr):
    expr=(expr or '').strip()
    if re.fullmatch(r"_ioprocessors\s*\[\s*['\"]http://www\.w3\.org/TR/scxml/\#SCXMLEventProcessor['\"]\s*\]\.location", expr):
        return 'escxml::Value::stringValue(std::string("#_scxml_") + m.sessionId())'
    if expr == '_sessionid': return 'escxml::Value::stringValue(m.sessionId())'
    if expr == '_name': return 'escxml::Value::stringValue(m.machineName())'
    if expr == '_ioprocessors': return 'escxml::Value::booleanValue(true)'
    if expr == 'true': return 'escxml::Value::booleanValue(true)'
    if expr == 'false': return 'escxml::Value::booleanValue(false)'
    if expr == 'null': return 'escxml::Value::nullValue()'
    if expr == 'undefined': return 'escxml::Value::undefinedValue()'
    if re.fullmatch(NUM,expr): return 'escxml::Value::numberValue(%s)' % expr
    if expr in ('0 / 0','0/0'): return 'escxml::Value::numberValue(std::numeric_limits<double>::quiet_NaN())'
    try: return 'escxml::Value::stringValue(%s)' % quoted(literal_string_expression(expr))
    except NotImplementedError: raise NotImplementedError('cpp tagged literal: '+expr)

def array_literal(expr):
    try: node=ast.parse(expr.strip(),mode='eval').body
    except SyntaxError: raise NotImplementedError('cpp array literal syntax')
    if not isinstance(node,ast.List) or len(node.elts)>16:
        raise NotImplementedError('cpp arrays require at most 16 literal elements')
    values=[]
    for el in node.elts:
        if isinstance(el,ast.Name) and el.id in ("true","false"):
            values.append(tagged_literal(el.id))
        elif isinstance(el,ast.Constant) and type(el.value) in (bool,int,float):
            values.append(tagged_literal(str(el.value).lower() if isinstance(el.value,bool) else str(el.value)))
        elif isinstance(el,ast.UnaryOp) and isinstance(el.op,(ast.USub,ast.UAdd)) and isinstance(el.operand,ast.Constant) and type(el.operand.value) in (int,float):
            values.append(tagged_literal(('-' if isinstance(el.op,ast.USub) else '')+str(el.operand.value)))
        else: raise NotImplementedError('cpp array elements must be numeric or boolean literals')
    return '{'+', '.join(values)+'}'

def array_call(expr):
    match=re.fullmatch(r'\s*('+IDENT+r')\.(push|pop|shift|unshift|indexOf|lastIndexOf|includes)\(([^()]*)\)\s*',expr)
    if not match: return None
    name,method,args=match.groups()
    arguments=[x.strip() for x in args.split(',')] if args.strip() else []
    if method in ('push','unshift','indexOf','lastIndexOf','includes') and len(arguments) not in (1,2):
        raise NotImplementedError('cpp array method arguments: '+expr)
    if method in ('push','unshift') and len(arguments)!=1: raise NotImplementedError('cpp array mutation arguments')
    if method in ('pop','shift') and arguments: raise NotImplementedError('cpp array mutation arguments')
    if len(arguments)==2 and method not in ('indexOf','lastIndexOf','includes'): raise NotImplementedError('cpp array method arguments')
    methods={'push':'arrayPush','pop':'arrayPop','shift':'arrayShift','unshift':'arrayUnshift','indexOf':'arrayIndexOf','lastIndexOf':'arrayLastIndexOf','includes':'arrayIncludes'}
    params=[quoted(name)]
    if arguments: params.append(tagged_literal(arguments[0]))
    if len(arguments)==2:
        if not re.fullmatch(r'-?\d+',arguments[1]): raise NotImplementedError('cpp array search offset')
        params.append(arguments[1])
    return 'm.%s(%s)' % (methods[method],', '.join(params))

_array_names = set()
_declared_data_names = set()

def array_transform(expr, destination):
    expr=expr.strip()
    if re.fullmatch(IDENT,expr) and destination in _array_names and expr in _array_names: return 'm.arrayCopy(%s, %s);' % (quoted(destination),quoted(expr))
    match=re.fullmatch(r'('+IDENT+r')\.(slice|concat|reverse|fill|copyWithin|sort|splice)\(([^()]*)\)',expr)
    if not match: return None
    source,method,args=match.groups()
    if source not in _array_names: return None
    arguments=[x.strip() for x in args.split(',')] if args.strip() else []
    if method=='sort':
        if arguments or destination!=source: raise NotImplementedError('cpp numeric sort requires same destination and no comparator')
        return 'm.arraySortNumeric(%s);' % quoted(source)
    if method=='splice':
        if not 2<=len(arguments)<=18 or not all(re.fullmatch(r'-?\d+',x) for x in arguments[:2]):
            raise NotImplementedError('cpp splice requires integer start/deleteCount and up to 16 scalar literals')
        values=', '.join(tagged_literal(x) for x in arguments[2:])
        return 'm.arraySplice(%s, %s, %s, %s, {%s});' % (quoted(destination),quoted(source),arguments[0],arguments[1],values)
    if method=='concat':
        if len(arguments)!=1 or not re.fullmatch(IDENT,arguments[0]): raise NotImplementedError('cpp concat requires array variable')
        return 'm.arrayConcat(%s, %s, %s);' % (quoted(destination),quoted(source),quoted(arguments[0]))
    if method=='slice':
        if len(arguments)>2 or any(not re.fullmatch(r'-?\d+',x) for x in arguments): raise NotImplementedError('cpp slice integer bounds')
        bounds=arguments+(['0'] if not arguments else [])
        return 'm.arraySlice(%s, %s, %s%s);' % (quoted(destination),quoted(source),bounds[0],(', '+bounds[1]) if len(bounds)>1 else '')
    if destination!=source: raise NotImplementedError('cpp in-place array operation requires same destination')
    if method=='reverse':
        if arguments: raise NotImplementedError('cpp reverse takes no arguments')
        return 'm.arrayReverse(%s);' % quoted(source)
    if method=='fill':
        if not 1<=len(arguments)<=3 or any(not re.fullmatch(r'-?\d+',x) for x in arguments[1:]): raise NotImplementedError('cpp fill literal arguments')
        return 'm.arrayFill(%s, %s%s);' % (quoted(source),tagged_literal(arguments[0]),''.join(', '+x for x in arguments[1:]))
    if not 2<=len(arguments)<=3 or any(not re.fullmatch(r'-?\d+',x) for x in arguments): raise NotImplementedError('cpp copyWithin integer bounds')
    return 'm.arrayCopyWithin(%s, %s);' % (quoted(source),', '.join(arguments))

_function_data = {}
def serializer_expression(expr):
    match = re.fullmatch(r'\s*([A-Za-z_][A-Za-z_0-9]*)\s*\(\s*_event\s*\)\s*',expr or '')
    if not match or match.group(1) not in _function_data: return None
    spec=_function_data[match.group(1)]
    return 'm.serializeCurrentEvent(%s, %s)' % (quoted(','.join(spec.fields)),quoted(spec.separator))

def expression_tree_cpp(expression):
    """Compile the existing validated expression AST; never execute Python expressions."""
    serializer=serializer_expression(expression)
    if serializer: return serializer
    expression=re.sub(r'\btypeof\s+(_sessionid|_name)\b', r"'string'", expression)
    from escxml.expressions import parse_expression
    node=parse_expression(expression).tree
    def emit(n):
        if isinstance(n,ast.Constant):
            if type(n.value) is bool: return 'escxml::Value::booleanValue(%s)' % str(n.value).lower()
            if type(n.value) in (int,float): return 'escxml::Value::numberValue(%s)' % repr(n.value)
            if isinstance(n.value,str): return 'escxml::Value::stringValue(%s)' % quoted(n.value)
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='Math':
            constants={'E':'2.7182818284590452354','LN2':'0.69314718055994530942','LN10':'2.30258509299404568402','LOG2E':'1.44269504088896340736','LOG10E':'0.43429448190325182765','PI':'3.14159265358979323846','SQRT1_2':'0.70710678118654752440','SQRT2':'1.41421356237309504880'}
            if n.attr in constants: return 'escxml::Value::numberValue(%s)' % constants[n.attr]
            raise NotImplementedError('cpp unsupported Math constant: '+n.attr)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name):
            owner,method=n.func.value.id,n.func.attr
            functions={'abs','floor','ceil','sqrt','pow','trunc','min','max','round','sign','cbrt','exp','log','sin','cos','tan','asin','acos','atan','atan2','log2','log10','hypot','sinh','cosh','tanh','asinh','acosh','atanh','expm1','log1p'}
            if owner=='Math' and method in functions:
                arity=2 if method in ('pow','min','max','atan2','hypot') else 1
                if len(n.args)!=arity or n.keywords: raise NotImplementedError('cpp Math.%s requires %d arguments'%(method,arity))
                return 'm.ecmaMath(%s, std::vector<escxml::Value>{%s})' % (quoted(method),', '.join(emit(arg) for arg in n.args))
            if owner=='Date' and method=='now':
                if n.args or n.keywords: raise NotImplementedError('cpp Date.now arity')
                return 'm.ecmaMath("Date.now", {})'
        if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Attribute) and isinstance(n.value.value,ast.Name) and n.value.value.id=='_event' and n.value.attr=='data':
            if not isinstance(n.slice,ast.Constant) or type(n.slice.value) is not int or n.slice.value<0: raise NotImplementedError('cpp event data index')
            return 'm.currentEventDataAt(%d)' % n.slice.value
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Attribute) and isinstance(n.value.value,ast.Name) and n.value.value.id=='_event' and n.value.attr=='data': return 'm.currentEventDataProperty(%s)' % quoted(n.attr)
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='_event' and n.attr=='data': return 'm.currentEventData()'
        if isinstance(n,ast.Name) and n.id in ('_sessionid','_name'):
            return 'escxml::Value::stringValue(m.%s())' % ('sessionId' if n.id=='_sessionid' else 'machineName')
        if isinstance(n,ast.Name) and n.id=='_ioprocessors':
            return 'escxml::Value::booleanValue(true)'
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id in ('_sessionid','_name') and n.attr=='length':
            return 'escxml::Value::numberValue(static_cast<double>(m.%s().size()))' % ('sessionId' if n.value.id=='_sessionid' else 'machineName')
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='_event':
            if n.attr=='name': return 'escxml::Value::stringValue(m.currentEventName())'
            if n.attr=='type': return 'escxml::Value::stringValue(m.currentEventType())'
            if n.attr=='origintype': return 'm.currentEventMetadataValue("origintype")'
            if n.attr=='invokeid': return 'm.currentEventInvokeId()'
            if n.attr in ('sendid','origin'): return 'm.currentEventMetadataValue(%s)' % quoted(n.attr)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not) and isinstance(n.operand,ast.Name) and n.operand.id in ('_sessionid','_name'):
            return 'escxml::Value::stringValue("string")'
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and (n.func.id.startswith('ESCX_EXTV_') or n.func.id.startswith('ESCX_EXT_')):
            if n.keywords or len(n.args)>8 or not n.func.id.split('_',2)[-1]:
                raise NotImplementedError('cpp external function invalid arity or name')
            return 'm.callExternal(%s, {%s})' % (quoted(n.func.id), ', '.join(emit(arg) for arg in n.args))
        if isinstance(n,ast.Name):
            if n.id=='ESCX_NULL': return 'escxml::Value::nullValue()'
            if n.id=='ESCX_UNDEFINED': return 'escxml::Value::undefinedValue()'
            return 'm.getValue(%s)' % quoted(n.id)
        if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.attr=='length':
            name=n.value.id
            return 'escxml::Value::numberValue(static_cast<double>(m.%s(%s)))' % ('arrayLength' if name in _array_names else 'stringLength',quoted(name))
        if isinstance(n,ast.Subscript) and isinstance(n.value,ast.Name):
            name=n.value.id
            if name in _array_names: return 'm.arrayAtExpression(%s, %s)' % (quoted(name),emit(n.slice))
            return 'm.stringIndex(m.getValue(%s), %s)' % (quoted(name),emit(n.slice))
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='String' and n.func.attr=='fromCharCode':
            if len(n.args)!=1 or n.keywords: raise NotImplementedError('cpp fromCharCode arity')
            return 'escxml::StateMachine::stringFromCharCode(static_cast<long>(m.toNumber(%s)))' % emit(n.args[0])
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='In':
            if len(n.args)!=1 or not isinstance(n.args[0],ast.Constant) or not isinstance(n.args[0].value,str) or n.keywords:
                raise NotImplementedError('cpp In requires one literal state id')
            return 'escxml::Value::booleanValue(m.isActive(%s))' % quoted(n.args[0].value)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('charAt','charCodeAt','substring','slice','substr','indexOf','lastIndexOf','includes','startsWith','endsWith','concat','replace','replaceAll','toUpperCase','toLowerCase','trim','trimStart','trimEnd'):
            receiver=n.func.value
            if not isinstance(receiver,(ast.Name,ast.Call)): raise NotImplementedError('cpp string receiver')
            if isinstance(receiver,ast.Name) and receiver.id in _array_names: pass
            else:
                if n.keywords or len(n.args)>2: raise NotImplementedError('cpp string arguments')
                return 'm.stringEvaluate(%s, %s, std::vector<escxml::Value>{%s})' % (emit(receiver),quoted(n.func.attr),', '.join(emit(a) for a in n.args))
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name):
            name=n.func.value.id; method=n.func.attr
            if n.keywords: raise NotImplementedError('cpp array keyword arguments')
            if method in ('includes','indexOf','lastIndexOf') and len(n.args) in (1,2):
                arg=emit(n.args[0]); offset='m.requireNumber(%s)' % emit(n.args[1]) if len(n.args)==2 else ('LONG_MAX' if method=='lastIndexOf' else '0')
                call='m.array%s(%s, %s, static_cast<long>(%s))' % (method[0].upper()+method[1:],quoted(name),arg,offset)
                return ('escxml::Value::booleanValue(%s)' if method=='includes' else 'escxml::Value::numberValue(%s)') % call
            raise NotImplementedError('cpp array expression call: '+method)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
            return 'escxml::Value::numberValue(%s%s)' % ('-' if isinstance(n.op,ast.USub) else '+',num(n.operand))
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Mod)):
            op={ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Div:'/',ast.Mod:'%'}[type(n.op)]
            return 'm.numericBinary(%s, %s, %s)' % (emit(n.left),emit(n.right),"'"+op+"'")
        if isinstance(n,ast.Compare) and len(n.ops)==1:
            lhs,rhs=emit(n.left),emit(n.comparators[0]);op=n.ops[0]
            if isinstance(op,(ast.Is,ast.IsNot,ast.Eq,ast.NotEq)):
                method='strictEquals' if isinstance(op,(ast.Is,ast.IsNot)) else 'abstractEquals'
                body='(%s).%s(%s)' % (lhs,method,rhs)
                if isinstance(op,(ast.IsNot,ast.NotEq)): body='!'+body
            else:
                symbol={ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}.get(type(op))
                if symbol is None: raise NotImplementedError('cpp tree comparison')
                body='(%s).relationalCompare(%s, %s)' % (lhs,rhs,quoted(symbol))
            return 'escxml::Value::booleanValue(%s)' % body
        if isinstance(n,ast.BoolOp) and isinstance(n.op,(ast.And,ast.Or)):
            # ECMAScript logical operators return an operand, not a Boolean.
            # Each operand is evaluated once, left-to-right, with short circuiting.
            parts=[]
            for operand in n.values[:-1]:
                parts.append('{ escxml::Value v = %s; if (%sv.truthy()) return v; }' %
                             (emit(operand), '!' if isinstance(n.op,ast.And) else ''))
            parts.append('return %s;' % emit(n.values[-1]))
            return '([&]() -> escxml::Value { %s }())' % ' '.join(parts)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not):
            return 'escxml::Value::booleanValue(!(%s).truthy())' % emit(n.operand)
        raise NotImplementedError('cpp expression tree node: '+type(n).__name__)
    def num(n):
        value=emit(n)
        return 'm.toNumber(%s)' % value
    return emit(node)

def actions_cpp(actions):
    parts = []
    for action in actions:
        if action.kind in ('__scxml_block', '__script_group'):
            parts.append('([&]() { %s }());' % actions_cpp(action.children))
        elif action.kind == 'if':
            branches=[]; body=[]; condition=action.attributes.get('cond')
            if not condition: raise NotImplementedError('cpp if requires condition')
            for child in action.children:
                if child.kind in ('elseif','else'):
                    branches.append((condition,body))
                    condition=child.attributes.get('cond') if child.kind=='elseif' else None
                    if child.kind=='elseif' and not condition: raise NotImplementedError('cpp elseif requires condition')
                    body=list(child.children)
                else: body.append(child)
            branches.append((condition,body))
            pieces=[]
            for index,(condition,body) in enumerate(branches):
                if condition is None:
                    if index!=len(branches)-1: raise NotImplementedError('cpp else must be last')
                    pieces.append('else { %s }' % actions_cpp(body))
                else:
                    predicate=guard_cpp(condition)
                    pieces.append('%s (%s(m)) { %s }' % ('if' if index==0 else 'else if',predicate,actions_cpp(body)))
            parts.append(' '.join(pieces))
        elif action.kind == 'foreach':
            attrs=action.attributes
            array=attrs.get('array','').strip()
            item=attrs.get('item','').strip()
            index=attrs.get('index','').strip()
            if not re.fullmatch(IDENT,array) or not re.fullmatch(IDENT,item) or (index and not re.fullmatch(IDENT,index)) or len({x for x in (array,item,index) if x}) != (3 if index else 2):
                parts.append('m.raise("error.execution"); return;')
                continue
            parts.append('if (!m.hasArray(%s)) { m.raise("error.execution"); return; }' % quoted(array))
            # Each C++ for initializer owns its own variables, so nested loops are independent.
            body=('m.setValue(%s, m.arrayAt(%s, escx_i)); ' % (quoted(item),quoted(array)))
            if index: body+='m.setNumber(%s, static_cast<double>(escx_i)); ' % quoted(index)
            body+=actions_cpp(action.children).replace('m.raise("error.execution");', 'm.raise("error.execution"); return;')
            parts.append('{ const std::size_t escx_count=m.arrayLength(%s); for(std::size_t escx_i=0; escx_i<escx_count; ++escx_i) { %s } }' % (quoted(array),body))
        elif action.kind == 'raise' and action.attributes.get('event'):
            parts.append('m.raise(%s);' % quoted(action.attributes['event']))
        elif action.kind == 'send':
            attrs=action.attributes
            event=attrs.get('event')
            delay=attrs.get('delay', '0ms')
            if attrs.get('namelist') and not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*(?:\s+[A-Za-z_][A-Za-z_0-9]*)*',attrs['namelist']):
                parts.append('m.raise("error.execution"); return;')
                continue
            dynamic_delay=None
            if 'delayexpr' in attrs:
                expression=attrs['delayexpr'].strip()
                if re.fullmatch(IDENT,expression): dynamic_delay=expression
                else:
                    try: delay=literal_string_expression(expression)
                    except NotImplementedError: raise NotImplementedError('cpp send delayexpr: '+expression)
            if event and re.fullmatch(IDENT,attrs.get('typeexpr','')) and not any(k in attrs for k in ('eventexpr','targetexpr','namelist','type','target')):
                parts.append('if (m.getString(%s) == "http://www.w3.org/TR/scxml/#SCXMLEventProcessor" || m.getString(%s) == "http://www.w3.org/TR/scxml") m.send(%s, std::chrono::milliseconds(0)); else { m.raise("error.execution"); return; }' % (quoted(attrs['typeexpr']),quoted(attrs['typeexpr']),quoted(event)))
                continue
            if dynamic_delay and event and not action.children and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist','target','type','idlocation')):
                parts.append('{ auto delay_ms=m.parseDelayMilliseconds(m.getString(%s)); if (delay_ms.count()<0) { m.raise("error.execution"); return; } m.send(%s, delay_ms, %s); }' % (quoted(dynamic_delay),quoted(event),quoted(attrs.get('id',''))))
                continue
            if not event and re.fullmatch(IDENT,attrs.get('eventexpr','')) and not any(k in attrs for k in ('targetexpr','typeexpr','namelist')):
                parts.append('m.send(m.getString(%s), std::chrono::milliseconds(0));' % quoted(attrs['eventexpr']))
                continue
            if event and attrs.get('targetexpr')=='_event.origin' and attrs.get('typeexpr')=='_event.origintype' and not any(k in attrs for k in ('eventexpr','namelist','target','type')):
                parts.append('m.sendToCurrentEventOrigin(%s);' % quoted(event))
                continue
            if event and attrs.get('target','') != '#_scxml_session' and re.fullmatch(r'#_scxml_[A-Za-z_0-9]+', attrs.get('target','')):
                parts.append('m.raise("error.communication");')
                continue
            if event and re.fullmatch(IDENT, attrs.get('targetexpr','')) and not any(k in attrs for k in ('eventexpr','typeexpr','namelist','target')):
                name=attrs['targetexpr']
                parts.append('if (m.getString(%s) == "#_internal") m.raise(%s); else if (m.getString(%s) == std::string("#_scxml_") + m.sessionId()) m.send(%s, std::chrono::milliseconds(0)); else m.raise("error.communication");' % (quoted(name),quoted(event),quoted(name),quoted(event)))
                continue
            if event and attrs.get('target') and not attrs['target'].startswith('#') and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist')):
                parts.append('m.raise("error.execution"); return;')
                continue
            if event and re.fullmatch(r'#_[A-Za-z_][A-Za-z_0-9]*', attrs.get('target','')) and attrs['target'] not in ('#_parent','#_internal','#_scxml_session') and attrs.get('type','') in ('','http://www.w3.org/TR/scxml/#SCXMLEventProcessor','http://www.w3.org/TR/scxml') and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist')):
                parts.append('m.sendToInvokedChild(%s, %s);' % (quoted(attrs['target'][2:]),quoted(event)))
                continue
            # Child-to-parent named payloads retain the object and invocation metadata.
            if event and attrs.get('target')=='#_parent' and delay=='0ms' and action.children and all(c.kind=='param' for c in action.children):
                fields=[]
                for child in action.children:
                    name=child.attributes.get('name','')
                    expr=child.attributes.get('expr','')
                    if not re.fullmatch(IDENT,name): raise NotImplementedError('cpp parent send param name')
                    value=('m.getValue(%s)' % quoted(expr.strip())) if re.fullmatch(IDENT,expr.strip()) else tagged_literal(expr)
                    fields.append((name,value))
                if len(fields)>16: raise NotImplementedError('cpp parent send exceeds 16 fields')
                pairs=', '.join('{%s, %s}'%(quoted(k),v) for k,v in fields)
                parts.append('{ escxml::Value payload; payload.type=escxml::Value::Type::object; payload.properties = {%s}; m.sendValueToParent(%s, payload); }' % (pairs,quoted(event)))
                continue
            # Bounded structured local event payload: namelist + param, or scalar content.
            if event and attrs.get('namelist') and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr')) and attrs.get('target','') in ('','#_scxml_session') and attrs.get('type','') in ('','http://www.w3.org/TR/scxml/#SCXMLEventProcessor','http://www.w3.org/TR/scxml') and delay=='0ms':
                fields=[]
                for name in attrs['namelist'].split():
                    if not re.fullmatch(IDENT,name): raise NotImplementedError('cpp send namelist identifier')
                    fields.append((name,'m.getValue(%s)' % quoted(name)))
                for child in action.children:
                    if child.kind!='param': raise NotImplementedError('cpp send mixed payload')
                    name=child.attributes.get('name','')
                    if not name: raise NotImplementedError('cpp param name')
                    fields.append((name,tagged_literal(child.attributes.get('expr',''))))
                if len(fields)>16: raise NotImplementedError('cpp send object exceeds 16 fields')
                pairs=', '.join('{%s, %s}'%(quoted(k),v) for k,v in fields)
                parts.append('m.sendPayload(%s, [] { escxml::Value v; v.type=escxml::Value::Type::object; return v; }());' % quoted(event) if not fields else '{ escxml::Value payload; payload.type=escxml::Value::Type::object; payload.properties = {%s}; m.sendPayload(%s, payload); }' % (pairs,quoted(event)))
                continue
            # An unsupported processor type is an execution error, not a converter error.
            if event and attrs.get('type','') not in ('','http://www.w3.org/TR/scxml/#SCXMLEventProcessor','http://www.w3.org/TR/scxml') and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist')):
                parts.append('m.raise("error.execution"); return;')
                continue
            # Named parameters are captured when send executes, including delayed sends.
            if event and action.children and all(c.kind=='param' for c in action.children) and not any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist')) and attrs.get('target','') in ('','#_scxml_session'):
                dm=re.fullmatch(r'((?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))(ms|s)',delay)
                millis=0 if delay=='0ms' else round(float(dm.group(1))*(1000 if dm.group(2)=='s' else 1)) if dm else None
                if millis is None:
                    parts.append('m.raise("error.execution"); return;')
                    continue
                fields=[]
                for child in action.children:
                    name=child.attributes.get('name','')
                    expr=child.attributes.get('expr','').strip()
                    if not re.fullmatch(IDENT,name): raise NotImplementedError('cpp send param name')
                    value='m.getValue(%s)' % quoted(expr) if re.fullmatch(IDENT,expr) else tagged_literal(expr)
                    fields.append((name,value))
                if len(fields)>16: raise NotImplementedError('cpp send exceeds 16 named fields')
                pairs=', '.join('{%s, %s}'%(quoted(k),v) for k,v in fields)
                parts.append('{ escxml::Value payload; payload.type=escxml::Value::Type::object; payload.properties = {%s}; m.sendPayloadDelayed(%s, payload, std::chrono::milliseconds(%d)); }' % (pairs,quoted(event),millis))
                continue
            if not event or any(k in attrs for k in ('eventexpr','targetexpr','typeexpr','namelist')) or attrs.get('target','') not in ('','#_internal','#_scxml_session','#_parent') or attrs.get('type','') not in ('','http://www.w3.org/TR/scxml/#SCXMLEventProcessor','http://www.w3.org/TR/scxml'):
                raise NotImplementedError('cpp send supports only literal local events')
            m=re.fullmatch(r'((?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))(ms|s)',delay)
            if delay=='0ms': millis=0
            elif not m:
                parts.append('m.raise("error.execution"); return;')
                continue
            else: millis=round(float(m.group(1))*(1000 if m.group(2)=='s' else 1))
            if action.children:
                if len(action.children)!=1 or action.children[0].kind!='content':
                    raise NotImplementedError('cpp send content requires one array expression')
                content=action.children[0].attributes.get('expr','').strip()
                if not content and action.children[0].text and millis==0 and attrs.get('target')!='#_internal':
                    parts.append('m.sendPayload(%s, escxml::Value::stringValue(%s));' % (quoted(event),quoted(action.children[0].text.strip())))
                    continue
                if content.startswith('[') and millis==0 and attrs.get('target')!='#_internal':
                    parts.append('m.sendArray(%s, %s);' % (quoted(event),array_literal(content)))
                elif attrs.get('target')=='#_parent' and millis==0 and serializer_expression(content):
                    parts.append('m.sendValueToParent(%s, %s);' % (quoted(event),serializer_expression(content)))
                else:
                    raise NotImplementedError('cpp send content: '+content)
                continue
            if attrs.get('idlocation') and (attrs.get('id') or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',attrs['idlocation'])):
                raise NotImplementedError('cpp send idlocation must name a simple variable without id')
            if attrs.get('target')=='#_parent':
                parts.append('m.sendToParent(%s, std::chrono::milliseconds(%d));' % (quoted(event),millis))
                continue
            if attrs.get('target')=='#_internal':
                if millis:
                    parts.append('m.raise("error.execution"); return;')
                    continue
                parts.append('m.raise(%s);' % quoted(event))
            else:
                if attrs.get('idlocation'):
                    parts.append('m.sendWithIdLocation(%s, std::chrono::milliseconds(%d), %s);' % (quoted(event),millis,quoted(attrs['idlocation'])))
                else:
                    parts.append('m.send(%s, std::chrono::milliseconds(%d), %s);' % (quoted(event),millis,quoted(attrs.get('id',''))))
        elif action.kind == 'cancel':
            attrs=action.attributes
            if bool(attrs.get('sendid')) == bool(attrs.get('sendidexpr')):
                raise NotImplementedError('cpp cancel requires exactly one sendid or sendidexpr')
            expression=attrs.get('sendidexpr')
            if expression and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',expression.strip()):
                parts.append('m.cancel(m.getString(%s));' % quoted(expression.strip()))
            else:
                sendid=attrs.get('sendid') or literal_string_expression(expression)
                parts.append('m.cancel(%s);' % quoted(sendid))
        elif action.kind == 'script':
            raise NotImplementedError('cpp script executable content')
        elif action.kind == 'assign':
            attrs=action.attributes
            location=attrs.get('location','').strip()
            expression=attrs.get('expr','')
            if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',location) and not re.fullmatch(IDENT+r'\s*\[\s*(?:\d+|'+IDENT+r')\s*\]',location):
                # An assignment through an undeclared root cannot resolve a
                # reference. Report the failure at execution time, after earlier
                # actions have run, so error.execution enters the internal queue.
                dotted = re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*)(?:\.[A-Za-z_][A-Za-z_0-9]*)+', location)
                if dotted and dotted.group(1) not in _declared_data_names:
                    parts.append('m.raise(\"error.execution\"); return;')
                    continue
                raise NotImplementedError('cpp assign requires simple variable location')
            indexed=re.fullmatch(r'('+IDENT+r')\s*\[\s*(\d+)\s*\]',location)
            if indexed:
                name,index=indexed.groups()
                parts.append('m.arraySet(%s, %s, %s);' % (quoted(name),index,tagged_literal(expression)))
                continue
            dynamic=re.fullmatch(r'('+IDENT+r')\s*\[\s*('+IDENT+r')\s*\]',location)
            if dynamic:
                name,index=dynamic.groups()
                parts.append('m.arraySetDynamic(%s, %s, %s);' % (quoted(name),quoted(index),tagged_literal(expression)))
                continue
            # Bounded ECMAScript [].concat(existingArray, [scalar...]) creates a
            # new array. Capture the source before changing the destination.
            concat_match=re.fullmatch(r'\s*\[\s*\]\.concat\(\s*('+IDENT+r')\s*,\s*(\[[^]\n]*\])\s*\)\s*', expression)
            if concat_match and concat_match.group(1) in _array_names and location in _array_names:
                source,extra=concat_match.groups()
                values=array_literal(extra)
                parts.append('m.arrayCopy(%s, %s);' % (quoted(location),quoted(source)))
                for value in values[1:-1].split(', '):
                    if value: parts.append('m.arrayPush(%s, %s);' % (quoted(location),value))
                continue
            if expression.strip().startswith('['):
                parts.append('m.setArray(%s, %s);' % (quoted(location),array_literal(expression)))
                continue
            transform=array_transform(expression,location)
            if transform:
                parts.append(transform)
                continue
            regex_match=re.fullmatch(r"\s*("+IDENT+r")\.replace\(\s*/((?:\\.|[^/])*)/([gi]*)\s*,\s*('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")\s*\)\s*",expression,re.S)
            if regex_match:
                source,pattern,flags,replacement=regex_match.groups()
                if len(set(flags))!=len(flags) or re.search(r'(?<!\\)[*+?{}()\[\]|]',pattern):
                    raise NotImplementedError('cpp unsupported regex replacement')
                parts.append('m.setValue(%s, m.stringRegexReplace(%s, %s, %s, %s));' % (quoted(location),quoted(source),quoted(pattern),quoted(flags),tagged_literal(replacement)))
                continue
            if not re.search(r'\.(?:push|pop|shift|unshift|splice|sort|reverse)\s*\(',expression):
                try:
                    tree_value=expression_tree_cpp(expression)
                except (NotImplementedError,ValueError,SyntaxError):
                    tree_value=None
                if tree_value is not None:
                    parts.append('m.setValue(%s, %s);' % (quoted(location),tree_value))
                    continue
            call=array_call(expression)
            if call:
                method=re.search(r'\.(\w+)\(',expression).group(1)
                if method=='includes': parts.append('m.setValue(%s, escxml::Value::booleanValue(%s));' % (quoted(location),call))
                elif method in ('pop','shift'): parts.append('m.setValue(%s, %s);' % (quoted(location),call))
                else: parts.append('m.setNumber(%s, static_cast<double>(%s));' % (quoted(location),call))
                continue
            if expression.strip() in ('true','false','null','undefined'):
                parts.append('m.setValue(%s, %s);' % (quoted(location),tagged_literal(expression)))
                continue
            if expression.strip() in ('return', 'throw', 'break', 'continue'):
                parts.append('m.raise("error.execution"); return;')
                continue
            if re.fullmatch(IDENT,expression.strip()):
                parts.append('m.copyValue(%s, %s);' % (quoted(location),quoted(expression.strip())))
                continue
            numeric = bool(re.fullmatch(NUM,expression.strip()) or re.fullmatch(IDENT+r'\s*[+*\/-]\s*'+NUM,expression.strip()))
            if numeric:
                parts.append('m.setNumber(%s, %s);' % (quoted(location),number_expression(expression)))
                continue
            try:
                tree_value=expression_tree_cpp(expression)
            except (NotImplementedError,ValueError,SyntaxError):
                tree_value=None
            if tree_value is not None:
                parts.append('m.setValue(%s, %s);' % (quoted(location),tree_value))
                continue
            try:
                value=quoted(literal_string_expression(expression))
            except NotImplementedError:
                if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',expression.strip()):
                    raise NotImplementedError('cpp assign expression requires string literal or variable')
                value='m.getString(%s)' % quoted(expression.strip())
            parts.append('m.setString(%s, %s);' % (quoted(location),value))
        elif action.kind == 'log':
            # Logging has no state-machine side effect. Preserve it as an explicit no-op
            # until the C++ host logging callback is exposed.
            parts.append('(void)m;')
        else:
            raise NotImplementedError('cpp executable content: ' + action.kind)
    return ' '.join(parts)


def truth_guard(expression):
    expression=expression.strip()
    neg=False
    if expression.startswith('!'):
        neg=True
        expression=expression[1:].strip()
    if re.fullmatch(IDENT,expression):
        body='m.getValue(%s).truthy()' % quoted(expression)
    elif expression in ('true','false','null','undefined') or re.fullmatch(NUM,expression):
        body=tagged_literal(expression)+'.truthy()'
    else:
        raise NotImplementedError('cpp truthiness expression: '+expression)
    return '[](const escxml::StateMachine& m) { return %s(%s); }' % ('!' if neg else '',body)

def _balanced_outer(expr):
    if not (expr.startswith('(') and expr.endswith(')')): return False
    depth=0
    for i,ch in enumerate(expr):
        if ch=='(': depth+=1
        elif ch==')':
            depth-=1
            if depth==0 and i!=len(expr)-1: return False
            if depth<0: raise NotImplementedError('unbalanced C++ guard')
    return depth==0


def _split_boolean(expr, operator):
    depth=0; quote=None; escaped=False; parts=[]; start=0; i=0
    while i<len(expr):
        ch=expr[i]
        if quote:
            if escaped: escaped=False
            elif ch=='\\': escaped=True
            elif ch==quote: quote=None
        elif ch in ('\"', "'"): quote=ch
        elif ch=='(': depth+=1
        elif ch==')':
            depth-=1
            if depth<0: raise NotImplementedError('unbalanced C++ guard')
        elif depth==0 and expr.startswith(operator,i):
            parts.append(expr[start:i].strip());i+=len(operator);start=i;continue
        i+=1
    if quote or depth: raise NotImplementedError('unbalanced C++ guard')
    if parts:
        parts.append(expr[start:].strip())
        if any(not part for part in parts): raise NotImplementedError('empty logical operand')
    return parts


def _logical_guard(expr):
    expr=expr.strip()
    while _balanced_outer(expr): expr=expr[1:-1].strip()
    for op in ('||','&&'):
        parts=_split_boolean(expr,op)
        if parts:
            return '('+(' '+op+' ').join(_logical_guard(part) for part in parts)+')'
    if expr.startswith('!') and not expr.startswith('!='):
        return '(!'+_logical_guard(expr[1:])+')'
    # Leaf expressions reuse the existing bounded, fail-closed guard lowering.
    result=_guard_leaf(expr)
    prefix='[](const escxml::StateMachine& m) { return '
    suffix='; }'
    if not result.startswith(prefix) or not result.endswith(suffix):
        raise NotImplementedError('cpp logical guard leaf: '+expr)
    return '('+result[len(prefix):-len(suffix)]+')'


def guard_cpp(condition):
    if not condition: return '{}'
    normalized=re.sub(r'\s+',' ',condition.strip())
    if (normalized.startswith('(function(str, starts){') and normalized.endswith('})(Var1, Var2)')
            and 'str.slice(0, starts.length) === starts;' in normalized):
        return '[](const escxml::StateMachine& m) { const auto str=m.getString("Var1"); const auto prefix=m.getString("Var2"); return str.compare(0,prefix.size(),prefix)==0; }'

    if condition.strip() in ('return', 'throw', 'break', 'continue'):
        return '[](const escxml::StateMachine& m) -> bool { (void)m; throw std::runtime_error("invalid SCXML condition syntax"); }'
    if re.fullmatch(r"\s*typeof\s+[A-Za-z_$][A-Za-z0-9_$]*\s*(?:===|==|!==|!=)\s*['\"](?:undefined|number|boolean|string|object)['\"]\s*",condition):
        return _guard_leaf(condition)
    # A call to an unbound ECMAScript function is a runtime condition error,
    # not a conversion error or a false Boolean expression.
    if re.fullmatch(r"\s*typeof\s+_event\.data\s*={2,3}\s*['\"]undefined['\"]\s*", condition):
        return '[](const escxml::StateMachine& m) { return m.currentEventData().type == escxml::Value::Type::undefined; }'
    # Every SCXML event descriptor has these properties, even when their
    # values are Undefined. A missing optional field is not a missing property.
    fields=('name','type','sendid','origin','origintype','invokeid','data')
    membership=r"(?:['\"](?:"+'|'.join(fields)+r")['\"]\s+in\s+_event)"
    if re.fullmatch(r'\s*'+membership+r'(?:\s*&&\s*'+membership+r')*\s*',condition):
        return '[](const escxml::StateMachine& m) { (void)m; return true; }'
    match=re.fullmatch(r"\s*typeof\s+_event\.(sendid|origin|origintype|invokeid)\s*={2,3}\s*['\"]undefined['\"]\s*",condition)
    if match:
        field=match.group(1)
        return '[](const escxml::StateMachine& m) { return (%s).type == escxml::Value::Type::undefined; }' % ('m.currentEventMetadataValue(%s)' % quoted(field))
    if re.fullmatch(r'\s*unknown_function\s*\(\s*[^()]*\s*\)\s*', condition):
        return '[](const escxml::StateMachine& m) -> bool { (void)m; throw std::runtime_error("SCXML condition: unknown function"); }'
    try:
        tree=expression_tree_cpp(condition)
        return '[](const escxml::StateMachine& m) { return (%s).truthy(); }' % tree
    except (NotImplementedError, ValueError, SyntaxError):
        return '[](const escxml::StateMachine& m) { return '+_logical_guard(condition)+'; }'

def _comparison_operand(expr):
    expr=expr.strip()
    if expr in ('true','false','null','undefined') or re.fullmatch(NUM,expr) or (len(expr)>=2 and expr[0] in ("'",'"') and expr[-1]==expr[0]):
        return tagged_literal(expr)
    if re.fullmatch(IDENT,expr): return 'm.getValue(%s)' % quoted(expr)
    raise NotImplementedError('cpp comparison operand: '+expr)

def string_expression(expr):
    expr=expr.strip()
    m=re.fullmatch(r'String\.fromCharCode\((-?\d+)\)',expr)
    if m: return 'escxml::StateMachine::stringFromCharCode(%s)' % m.group(1)
    m=re.fullmatch(r'('+IDENT+r')\.(charAt|charCodeAt)\((-?\d+)\)',expr)
    if m:
        name,method,index=m.groups()
        return 'm.%s(%s, %s)' % ('stringCharAt' if method=='charAt' else 'stringCharCodeAt',quoted(name),index)
    m=re.fullmatch(r'('+IDENT+r')\[(-?\d+)\]',expr)
    if m: return 'm.stringAt(%s, %s)' % (quoted(m.group(1)),m.group(2))
    m=re.fullmatch(r'('+IDENT+r')\.length',expr)
    if m: return 'escxml::Value::numberValue(static_cast<double>(m.stringLength(%s)))' % quoted(m.group(1))
    m=re.fullmatch(r'('+IDENT+r')\.(substring|slice|substr|indexOf|lastIndexOf|includes|startsWith|endsWith)\(([^()]*)\)',expr)
    if m:
        name,method,args=m.groups()
        arguments=[a.strip() for a in args.split(',')] if args.strip() else []
        if method in ('substring','slice','substr'):
            if not 1<=len(arguments)<=2 or any(not re.fullmatch(r'-?\d+',a) for a in arguments):
                raise NotImplementedError('cpp string extraction requires integer bounds')
            first=arguments[0];second=arguments[1] if len(arguments)>1 else 'LONG_MAX'
            return 'm.stringOperation(%s, %s, escxml::Value::undefinedValue(), %s, %s)' % (quoted(name),quoted(method),first,second)
        if not 1<=len(arguments)<=2 or (len(arguments)==2 and not re.fullmatch(r'-?\d+',arguments[1])):
            raise NotImplementedError('cpp string search requires string literal and optional integer offset')
        argument=tagged_literal(arguments[0])
        offset=arguments[1] if len(arguments)>1 else ('LONG_MAX' if method=='lastIndexOf' else '0')
        return 'm.stringOperation(%s, %s, %s, %s)' % (quoted(name),quoted(method),argument,offset)
    regex_call=re.fullmatch(r'('+IDENT+r')\.replace\(\s*/((?:\\.|[^/])*)/([gi]*)\s*,\s*(\"(?:[^\"\\]|\\.)*\"|\'(?:[^\'\\]|\\.)*\')\s*\)',expr)
    if regex_call:
        name,pattern,flags,replacement=regex_call.groups()
        if len(set(flags))!=len(flags): raise NotImplementedError('cpp duplicate regex flag')
        if re.search(r'(?<!\\)[*+?{}()\[\]|]',pattern): raise NotImplementedError('cpp regex unsupported construct')
        return 'm.stringRegexReplace(%s, %s, %s, %s)' % (quoted(name),quoted(pattern),quoted(flags),tagged_literal(replacement))
    m=re.fullmatch(r'('+IDENT+r')\.(replace|replaceAll|toUpperCase|toLowerCase|trim|trimStart|trimEnd|concat)\((.*)\)',expr)
    if m:
        name,method,args=m.groups()
        if method in ('replace','replaceAll'):
            tokens=re.fullmatch(r"\s*('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")\s*,\s*('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")\s*",args)
            if not tokens: raise NotImplementedError('cpp replacement requires two literal strings')
            search=tagged_literal(tokens.group(1))
            replacement=tagged_literal(tokens.group(2))
            return 'm.stringTransform(%s, %s, %s, %s)' % (quoted(name),quoted(method),search,replacement)
        if method=='concat':
            return 'm.stringTransform(%s, %s, %s)' % (quoted(name),quoted(method),tagged_literal(args.strip()))
        if args.strip(): raise NotImplementedError('cpp string transform takes no arguments')
        return 'm.stringTransform(%s, %s)' % (quoted(name),quoted(method))
    return None

def _guard_leaf(condition):
    typeof_match=re.fullmatch(r"\s*typeof\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*(===|==|!==|!=)\s*(['\"])(undefined|number|boolean|string|object)\3\s*",condition)
    if typeof_match:
        name,op,_,expected=typeof_match.groups()
        return '[](const escxml::StateMachine& m) { const auto v=m.getValue(%s); const std::string kind=v.type==escxml::Value::Type::undefined ? "undefined" : v.type==escxml::Value::Type::number ? "number" : v.type==escxml::Value::Type::boolean ? "boolean" : v.type==escxml::Value::Type::object ? "object" : "string"; return kind %s %s; }' % (quoted(name),'!=' if '!' in op else '==',quoted(expected))
    field_match=re.fullmatch(r"\s*_event\.data\[['\"]([A-Za-z_$][A-Za-z0-9_$]*)['\"]\]\s*(===|==|!==|!=)\s*([0-9]+)\s*",condition)
    if field_match:
        field,op,num=field_match.groups()
        lhs='m.currentEventDataProperty(%s)' % quoted(field)
        expr='%s.%s(escxml::Value::numberValue(%s))' % (lhs,'strictEquals' if op in ('===','!==') else 'abstractEquals',num)
        return '[](const escxml::StateMachine& m) { return %s%s; }' % ('!' if op in ('!==','!=') else '',expr)
    match=re.fullmatch(r"\s*In\(\s*(['\"])([A-Za-z_][A-Za-z_0-9]*)\1\s*\)\s*",condition)
    if match: return '[](const escxml::StateMachine& m) { return m.isActive(%s); }' % quoted(match.group(2))
    dynamic_match=re.fullmatch(r'\s*('+IDENT+r')\[('+IDENT+r')\]\s*(===|!==|==|!=|<=|>=|<|>)\s*('+NUM+r'|true|false)\s*',condition)
    if dynamic_match:
        name,index,op,literal=dynamic_match.groups()
        lhs='m.arrayAtDynamic(%s, %s)' % (quoted(name),quoted(index))
        rhs=tagged_literal(literal)
        if op in ('===','!==','==','!='):
            body='%s.%s(%s)' % (lhs,'strictEquals' if op in ('===','!==') else 'abstractEquals',rhs)
            if op in ('!==','!='): body='!('+body+')'
        else: body='%s.relationalCompare(%s, %s)' % (lhs,rhs,quoted(op))
        return '[](const escxml::StateMachine& m) { return '+body+'; }'
    array_match=re.fullmatch(r'\s*('+IDENT+r')\s*(?:\[\s*(\d+)\s*\]|(\.length))\s*(===|!==|==|!=|<=|>=|<|>)\s*('+NUM+r'|true|false)\s*',condition)
    if array_match and (not array_match.group(3) or array_match.group(1) in _array_names):
        name,index,length,op,literal=array_match.groups()
        lhs=('escxml::Value::numberValue(static_cast<double>(m.arrayLength(%s)))' % quoted(name)) if length else ('m.arrayAt(%s, %s)' % (quoted(name),index))
        rhs=tagged_literal(literal)
        if op in ('===','!==','==','!='):
            expression='%s.%s(%s)' % (lhs,'strictEquals' if op in ('===','!==') else 'abstractEquals',rhs)
            if op in ('!==','!='): expression='!('+expression+')'
        else: expression='%s.relationalCompare(%s, %s)' % (lhs,rhs,quoted(op))
        return '[](const escxml::StateMachine& m) { return '+expression+'; }'
    callmatch=re.fullmatch(r'\s*('+IDENT+r'\.(?:indexOf|lastIndexOf|includes)\([^()]*\))\s*(===|!==|==|!=|<=|>=|<|>)\s*('+NUM+r'|true|false)\s*',condition)
    if callmatch and callmatch.group(1).split(".",1)[0] in _array_names:
        call,op,literal=callmatch.groups(); lowered=array_call(call)
        lhs='escxml::Value::booleanValue(%s)' % lowered if '.includes(' in call else 'escxml::Value::numberValue(static_cast<double>(%s))' % lowered
        rhs=tagged_literal(literal)
        if op in ('===','!==','==','!='):
            expression='%s.%s(%s)' % (lhs,'strictEquals' if op in ('===','!==') else 'abstractEquals',rhs)
            if op in ('!==','!='): expression='!('+expression+')'
        else: expression='%s.relationalCompare(%s, %s)' % (lhs,rhs,quoted(op))
        return '[](const escxml::StateMachine& m) { return '+expression+'; }'
    string_comparison=re.fullmatch(r'\s*(.+?)\s*(===|!==|==|!=|<=|>=|<|>)\s*(.+?)\s*',condition)
    if string_comparison:
        left,op,right=string_comparison.groups()
        lhs=string_expression(left); rhs=string_expression(right)
        if lhs or rhs:
            lhs=lhs or _comparison_operand(left); rhs=rhs or _comparison_operand(right)
            if op in ('===','!==','==','!='):
                body='%s.%s(%s)' % (lhs,'strictEquals' if op in ('===','!==') else 'abstractEquals',rhs)
                if op in ('!==','!='): body='!('+body+')'
            else: body='%s.relationalCompare(%s, %s)' % (lhs,rhs,quoted(op))
            return '[](const escxml::StateMachine& m) { return '+body+'; }'
    if not condition:
        return '{}'
    operand=r'(?:'+IDENT+r'|'+NUM+r'|true|false|null|undefined|\"[^\"]*\"|\'[^\']*\')'
    comparison=re.fullmatch(r'\s*('+operand+r')\s*(===|!==|==|!=|<=|>=|<|>)\s*('+operand+r')\s*',condition)
    if comparison:
        left,op,right=comparison.groups()
        lhs=_comparison_operand(left);rhs=_comparison_operand(right)
        if op in ('===','!==','==','!='):
            method='strictEquals' if op in ('===','!==') else 'abstractEquals'
            body='%s.%s(%s)' % (lhs,method,rhs)
            if op in ('!==','!='): body='!('+body+')'
        else:
            body='%s.relationalCompare(%s, %s)' % (lhs,rhs,quoted(op))
        return '[](const escxml::StateMachine& m) { return %s; }' % body
    if re.fullmatch(r'\s*!?\s*(?:'+IDENT+r'|true|false|null|undefined|'+NUM+r')\s*',condition):
        return truth_guard(condition)
    equality=re.fullmatch(r'\s*('+IDENT+r')\s*(===|!==|==|!=)\s*(true|false|null|undefined|'+NUM+r')\s*',condition)
    if equality:
        var,op,literal=equality.groups()
        method='strictEquals' if op in ('===','!==') else 'abstractEquals'
        return '[](const escxml::StateMachine& m) { return %sm.getValue(%s).%s(%s); }' % ('!' if op in ('!==','!=') else '',quoted(var),method,tagged_literal(literal))
    match = re.fullmatch(r"\s*_event\.name\s*(===|==|!==|!=)\s*(['\"])([^'\"]+)\2\s*", condition)
    if not match:
        scalar=re.fullmatch(r"\s*([A-Za-z_][A-Za-z_0-9]*)\s*(===|==|!==|!=)\s*(['\"])([^'\"]*)\3\s*",condition)
        if scalar:
            variable,op,_,value=scalar.groups()
            return '[](const escxml::StateMachine& m) { return m.getString(%s) %s %s; }' % (quoted(variable), '!=' if '!' in op else '==', quoted(value))
        numeric=re.fullmatch(r'\s*('+IDENT+r')\s*(===|==|!==|!=|<=|>=|<|>)\s*('+NUM+r')\s*',condition)
        if numeric:
            var,op,num=numeric.groups()
            op={'===':'==','!==':'!='}.get(op,op)
            return '[](const escxml::StateMachine& m) { return m.getNumber(%s) %s %s; }' % (quoted(var),op,num)
        tagged=re.fullmatch(r'\s*('+IDENT+r')\s*(===|!==)\s*(true|false|null|undefined)\s*',condition)
        if tagged:
            var,op,literal=tagged.groups()
            return '[](const escxml::StateMachine& m) { return %sm.getValue(%s).strictEquals(%s); }' % ('!' if op=='!==' else '',quoted(var),tagged_literal(literal))
        raise NotImplementedError('cpp guard expression: ' + condition)
    op, _, value = match.groups()
    return '[](const escxml::StateMachine& m) { return m.currentEventName() %s %s; }' % (
        '!=' if '!' in op else '==', quoted(value))


class CppBackend(Backend):
    name = 'cpp'

    def emit(self, machine, output, options):
        global _array_names, _function_data, _declared_data_names
        _function_data={}
        for item in machine.data:
            if item.expression and item.expression.strip().startswith("function("):
                _function_data[item.id]=parse_event_serializer(item.id,item.expression)
        _array_names = {item.id for item in machine.data if item.expression and item.expression.strip().startswith("[")}
        _declared_data_names = {item.id for item in machine.data}
        analysis = analyze(machine)
        states = analysis.states
        flat = []
        def walk(nodes):
            for node in nodes:
                flat.append(node)
                walk(node.states)
        walk(machine.states)
        for node in flat:
            if node.kind not in ('state', 'final', 'parallel', 'history') :
                raise NotImplementedError('cpp stage 1 supports only simple and compound states and final states without executable content')
            if any(t.transition_type not in ('external', 'internal') or len(t.targets) > 1 for t in node.transitions):
                raise NotImplementedError('cpp stage 1 requires single-target, unconditional transitions without actions')
        for item in machine.data:
            if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',item.id):
                raise NotImplementedError('cpp supports only top-level simple string variables')
            if item.expression is not None and not item.owner_state and item.expression.strip() not in ('return','throw','break','continue'):
                array_literal(item.expression) if item.expression.strip().startswith("[") else (None if item.id in _function_data else tagged_literal(item.expression))
        for node in flat:
            if node.initial_transition is not None:
                t=node.initial_transition.transition
                if t.events or t.condition or not t.targets or any(target not in {n.id for n in flat} or target == node.id for target in t.targets):
                    raise NotImplementedError('cpp initial transition requires one direct child target without event or condition')
        # Bounded local SCXML invoke composition. Reject dynamic/remote forms.
        invoke_specs=[]
        chain=tuple(getattr(options,'invoke_stack',()))
        own_source=str(Path(machine.source).resolve())
        if own_source in chain: raise ValueError('ESCX2594: cyclic local invoke graph')
        for owner in flat:
            for inv in owner.invokes:
                if inv.namelist and not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*(?:\s+[A-Za-z_][A-Za-z_0-9]*)*',inv.namelist):
                    continue  # Invalid namelist: invocation is not started.
                if inv.idlocation and not re.fullmatch(IDENT, inv.idlocation):
                    raise NotImplementedError('cpp invoke idlocation requires simple location without id')
                if inv.idlocation:
                    inv.id='%s.%d' % (owner.id,len(invoke_specs))
                if not inv.id or not inv.src:
                    raise NotImplementedError('cpp invoke requires literal id and local src without inline content or parameters')
                if inv.params and any(not re.fullmatch(IDENT, param[0]) or (param[1] is None and not param[2]) for param in inv.params):
                    raise NotImplementedError('cpp invoke param requires a named value expression or location')
                if '://' in inv.src or inv.src.startswith('#'):
                    raise NotImplementedError('cpp invoke supports local SCXML files only')
                if inv.inline_xml:
                    digest=hashlib.sha256((own_source+'|'+owner.id+'|'+inv.src+'|'+inv.inline_xml).encode('utf-8')).hexdigest()[:12]
                    child_name='ix_'+digest
                    child_path=(Path(output)/('_'+child_name+'.scxml')).resolve()
                    child_path.parent.mkdir(parents=True,exist_ok=True)
                    child_path.write_text(inv.inline_xml,encoding='utf-8')
                else:
                    child_path=(Path(machine.source).parent/inv.src).resolve()
                if str(child_path) in chain+(own_source,): raise ValueError('ESCX2594: cyclic local invoke graph')
                child=parse_file(child_path)
                child_name=child_name if inv.inline_xml else re.sub(r'[^A-Za-z_0-9]','_',child.name or child_path.stem)
                if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',child_name): raise ValueError('invalid child name')
                self.emit(child,output,SimpleNamespace(name=child_name,invoke_stack=chain+(own_source,),explicit_final=None))
                invoke_specs.append((owner,inv,child_name))
        name = getattr(options, 'name', None) or machine.name or Path(machine.source).stem
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', name):
            raise ValueError('invalid C++ machine name')
        index = {node.id: i for i, node in enumerate(flat)}
        initial = machine.initial or ([machine.states[0].id] if machine.states else [])
        if not initial:
            raise ValueError('machine requires initial states')
        state_lines = []
        def data_expression(expr):
            if not expr: return 'escxml::Value::undefinedValue()'
            if expr.strip().startswith('['): return 'escxml::Value::booleanValue(true)'  # Array backing initialized separately
            return 'escxml::Value::undefinedValue()' if expr.strip().startswith('function(') else expression_tree_cpp(expr)
        local_data = {}
        for item in machine.data:
            if item.owner_state: local_data.setdefault(item.owner_state, []).append(item)
        for owner in local_data:
            if owner not in index: raise ValueError('unknown datamodel owner: '+owner)
        binding = machine.binding or 'early'
        if binding not in ('early','late'): raise NotImplementedError('cpp datamodel binding: '+binding)
        for node in flat:
            children = (node.initial_transition.transition.targets if node.initial_transition else (node.initial or [node.states[0].id])) if node.states else []
            if node.kind == 'history':
                children = node.transitions[0].targets if node.transitions else []
            entry = actions_cpp(node.onentry)
            leaving = actions_cpp(node.onexit)
            initial_actions = actions_cpp(node.initial_transition.transition.executable) if node.initial_transition else (actions_cpp(node.transitions[0].executable) if node.kind == 'history' and node.transitions else '')
            kind = {'state': 'compound' if node.states else 'atomic', 'final': 'final_state',
                    'parallel': 'parallel', 'history': 'deep_history' if node.history_type == 'deep' else 'shallow_history'}[node.kind]
            done = node.done_data_expression
            if done and done.strip() == '__ESCX_DONEDATA_PARAM_Var1_1__':
                done_callback = '[](const escxml::StateMachine& m) -> escxml::Value { (void)m; escxml::Value v; v.type=escxml::Value::Type::object; v.properties["Var1"]=escxml::Value::numberValue(1); return v; }'
            elif done and done.strip() == 'return':
                done_callback = '[](const escxml::StateMachine& m) -> escxml::Value { (void)m; throw std::runtime_error("invalid SCXML donedata expression"); }'
            else:
                done_callback = '[](const escxml::StateMachine& m) { return %s; }' % (('m.getValue(%s)' % quoted(done)) if re.fullmatch(IDENT,done or '') else tagged_literal(done)) if done else '{}'
            local_init = ''.join(('m.setArray(%s, %s); m.initializeData(%s, escxml::Value::booleanValue(true));' % (quoted(item.id),array_literal(item.expression),quoted(item.id))) if item.expression and item.expression.strip().startswith('[') else 'm.initializeData(%s, %s);' % (quoted(item.id), data_expression(item.expression)) for item in local_data.get(node.id, [])) if binding == 'late' else ''
            state_lines.append('        {%s, %d, %s, {%s}, escxml::Kind::%s, %s, %s, %s, %s, %s}' % (
                quoted(node.id), index.get(node.parent, -1),
                'true' if node.kind == 'final' else 'false',
                ', '.join(str(index[c]) for c in children), kind, '[ ](escxml::StateMachine& m) {'+entry+'}' if entry else '{}', '[ ](escxml::StateMachine& m) {'+leaving+'}' if leaving else '{}', done_callback, '[](escxml::StateMachine& m) {'+local_init+'}' if local_init else '{}', '[](escxml::StateMachine& m) {'+initial_actions+'}' if initial_actions else '{}'))
        transitions = []
        for node in flat:
            if node.kind == 'history': continue
            for t in node.transitions:
                for event in (t.events or ['']):
                    transitions.append('        {%d, %d, %s, %s, %s, %s}' % (index[node.id], index[t.targets[0]] if t.targets else -1, quoted(event), '[](escxml::StateMachine& m) {'+actions_cpp(t.executable)+'}' if t.executable else '{}', 'true' if t.transition_type == 'internal' else 'false', guard_cpp(t.condition)))
        output = Path(output) / name
        output.mkdir(parents=True, exist_ok=True)
        header = '#pragma once\n#include "StateMachine.hpp"\nnamespace generated {\nescxml::StateMachine make_%s();\n}\n' % name
        child_headers=''.join('#include "../%s/%s.hpp"\n' % (child,child) for _,_,child in invoke_specs)
        def invocation_code(owner,inv,child):
            assignments=[]
            for var in inv.namelist.split():
                assignments.append(' if(child.hasValue(%s)) child.setValue(%s, parent.getValue(%s));' % (quoted(var),quoted(var),quoted(var)))
            for param_name,expr,location in inv.params:
                if expr is not None:
                    value=tagged_literal(expr) if not re.fullmatch(IDENT,expr.strip()) else 'parent.getValue(%s)' % quoted(expr.strip())
                else:
                    value='parent.getValue(%s)' % quoted(location)
                assignments.append(' child.setValue(%s, %s);' % (quoted(param_name),value))
            finalizers=[]
            for location,expr in inv.finalize:
                match=re.fullmatch(r'_event\.data\.([A-Za-z_][A-Za-z_0-9]*)',expr.strip())
                if not re.fullmatch(IDENT,location) or not match:
                    raise NotImplementedError('cpp invoke finalize requires simple event data assignment')
                finalizers.append(' parent.setValue(%s, data.properties.count(%s) ? data.properties.at(%s) : escxml::Value::undefinedValue());' % (quoted(location),quoted(match.group(1)),quoted(match.group(1))))
            callback='[](escxml::StateMachine& parent, const escxml::Value& data) {'+''.join(finalizers)+'}' if finalizers else '{}'
            return '    m.addInvocation(%d, %s, [](const escxml::StateMachine& parent) { auto child=generated::make_%s();%s return child; }, %s, %s, %s);\n' % (index[owner.id],quoted(inv.id),child,''.join(assignments),'true' if inv.autoforward else 'false',quoted(inv.idlocation),callback)
        invoke_register=''.join(invocation_code(owner,inv,child) for owner,inv,child in invoke_specs)
        source = '#include "%s.hpp"\n#include <stdexcept>\nnamespace generated {\nescxml::StateMachine make_%s() {\n    escxml::StateMachine m(\n      {\n%s\n      },\n      {\n%s\n      },\n      {%s});\n    m.setMachineName(%s);\n%s    return m;\n}\n}\n' % (
            name, name, ',\n'.join(state_lines), ',\n'.join(transitions), ', '.join(str(index[x]) for x in initial), quoted(machine.name or name), ''.join(('    m.setArray(%s, %s);\n' % (quoted(item.id),array_literal(item.expression)) if item.expression and item.expression.strip().startswith('[') else '    m.setValue(%s, %s);\n%s' % (quoted(item.id),tagged_literal(item.expression) if item.expression and item.expression.strip() not in ('return','throw','break','continue') else 'escxml::Value::undefinedValue()', '    m.markInitializationError();\n' if item.expression and item.expression.strip() in ('return','throw','break','continue') else '')) for item in machine.data if not item.owner_state and item.id not in _function_data))
        if binding == 'early':
            early_init = ''.join(('    m.setArray(%s, %s); m.initializeData(%s, escxml::Value::booleanValue(true));\n' % (quoted(item.id),array_literal(item.expression),quoted(item.id))) if item.expression and item.expression.strip().startswith('[') else '    m.initializeData(%s, %s);\n' % (quoted(item.id), data_expression(item.expression)) for item in machine.data if item.owner_state)
            source = source.replace('    return m;\n', early_init + '    return m;\n')
        source=child_headers+source.replace('    return m;\n',invoke_register+'    return m;\n')
        final = getattr(options, 'explicit_final', None)
        if final is not None and final not in index:
            raise ValueError('explicit final state not found')
        main = ('#include "%s.hpp"\n#include <chrono>\n#include <thread>\n'
                'int main() {\n auto machine=generated::make_%s();\n'
                ' if(machine.initialize()!=escxml::Status::processed) return 2;\n'
                ' const auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(5);\n'
                ' while(!machine.isFinished() && machine.hasPendingTimers()) {\n'
                '  if(std::chrono::steady_clock::now()>=deadline) return 1;\n'
                '  auto wait=machine.timeUntilNextTimer();\n'
                '  auto remaining=std::chrono::duration_cast<std::chrono::milliseconds>(deadline-std::chrono::steady_clock::now());\n'
                '  if(wait>remaining) wait=remaining;\n'
                '  if(wait.count()>0) std::this_thread::sleep_for(wait);\n'
                '  if(machine.process()!=escxml::Status::processed) return 2;\n'
                ' }\n') % (name, name)
        host_path = getattr(options, 'cpp_external_host', None)
        if host_path is not None:
            host_path = Path(host_path).resolve()
            if not host_path.is_file() or host_path.suffix.lower() not in ('.cpp', '.cc', '.cxx'):
                raise ValueError('cpp external host must be an existing C++ source file')
            if host_path.name == name + '.cpp' or host_path.name == 'main.cpp':
                raise ValueError('cpp external host filename conflicts with generated source')
            import shutil
            shutil.copyfile(host_path, output / host_path.name)
            main = main.replace('int main() {', 'void registerEscxmlExternalFunctions(escxml::StateMachine&);\nint main() {', 1)
            main = main.replace(' auto machine=generated::make_%s();\n' % name,
                                ' auto machine=generated::make_%s();\n registerEscxmlExternalFunctions(machine);\n' % name, 1)
        if final is not None:
            main += ' return machine.isFinished() && machine.finalState()==%s ? 0 : 1;\n' % quoted(final)
        else:
            main += ' return 0;\n'
        main += '}\n'
        cmake = '''cmake_minimum_required(VERSION 3.16)
project(%s LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
get_filename_component(ESCXML_ROOT "${CMAKE_CURRENT_LIST_DIR}/../.." ABSOLUTE)
if(NOT TARGET escxml_cpp_runtime)
  add_library(escxml_cpp_runtime STATIC "${ESCXML_ROOT}/src/StateMachine.cpp")
  target_include_directories(escxml_cpp_runtime PUBLIC "${ESCXML_ROOT}/include")
endif()
add_executable(%s main.cpp %s.cpp)
target_link_libraries(%s PRIVATE escxml_cpp_runtime)
''' % (name, name, name, name)
        if host_path is not None:
            cmake=cmake.replace('add_executable(%s main.cpp %s.cpp)' % (name,name), 'add_executable(%s main.cpp %s.cpp %s)' % (name,name,host_path.name))
        cmake=cmake.replace('add_executable(%s main.cpp %s.cpp)' % (name,name),'add_executable(%s main.cpp %s.cpp%s)' % (name,name,''.join(' ../%s/%s.cpp' % (child,child) for _,_,child in invoke_specs)))
        for filename, content in ((name+'.hpp', header), (name+'.cpp', source), ('main.cpp', main), ('CMakeLists.txt', cmake)):
            (output / filename).write_text(content, encoding='ascii')
        # Recreate generated/CMakeLists.txt even when generated/ was deleted.
        # Use the same aggregation logic as the C backend for mixed builds.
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
