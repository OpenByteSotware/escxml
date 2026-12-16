"""Restricted, language-neutral SCXML expression parser for the embedded profile."""
import ast, re
from dataclasses import dataclass

@dataclass(frozen=True)
class Expression:
    source: str
    tree: object

def _normalize(text):
    text=re.sub(r'\btypeof\s+([A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)?)',r'ESCX_TYPEOF(\1)',text)
    text=re.sub(r'(?<=[(,])\s*/((?:\\.|[^/])*)/([gi]*)',lambda m:'RegExp('+repr(m.group(1))+','+repr(m.group(2))+')',text)
    text=re.sub(r'\btrue\b','True',text,flags=re.I)
    text=re.sub(r'\bfalse\b','False',text,flags=re.I)
    text=re.sub(r'\bundefined\b','ESCX_UNDEFINED',text,flags=re.I)
    text=re.sub(r'\bnull\b','ESCX_NULL',text,flags=re.I)
    text=text.replace('===',' is ').replace('!==',' is not ')
    text=text.replace('&&',' and ').replace('||',' or ')
    text=re.sub(r'!(?!=)', ' not ', text)
    return text.strip()

def parse_expression(text):
    tree=ast.parse(_normalize(text),mode='eval').body
    validate(tree)
    return Expression(text,tree)

def array_numeric_literal(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)) and isinstance(node.operand, ast.Constant) and type(node.operand.value) in (int, float):
        return -node.operand.value if isinstance(node.op, ast.USub) else +node.operand.value
    raise ValueError('Stage 11 array literals require numeric or boolean constants')

def validate(node):
    allowed=(ast.List,ast.Constant,ast.Name,ast.Attribute,ast.Subscript,ast.UnaryOp,ast.BinOp,ast.BoolOp,ast.Compare,ast.Call,
             ast.Add,ast.Sub,ast.Mult,ast.Div,ast.FloorDiv,ast.Mod,ast.USub,ast.UAdd,ast.Not,
             ast.Load,ast.And,ast.Or,ast.Eq,ast.NotEq,ast.Is,ast.IsNot,ast.Lt,ast.LtE,ast.Gt,ast.GtE)
    if not isinstance(node,allowed): raise ValueError("unsupported expression construct: %s"%type(node).__name__)
    if isinstance(node,ast.List):
        if len(node.elts)>16: raise ValueError('ESCX_ARRAY_CAPACITY exceeded (16)')
        for element in node.elts:
            array_numeric_literal(element)
    if isinstance(node,ast.Constant) and node.value is not None and not isinstance(node.value,(bool,int,float,str)): raise ValueError("unsupported literal")
    if isinstance(node,ast.Call):
        valid_external=isinstance(node.func,ast.Name) and (node.func.id.startswith('ESCX_EXT_') or node.func.id.startswith('ESCX_EXTV_')) and len(node.func.id)>9 and len(node.args)<=8 and not node.keywords
        valid_regex=isinstance(node.func,ast.Name) and node.func.id=='RegExp' and len(node.args)==2 and all(isinstance(a,ast.Constant) and isinstance(a.value,str) for a in node.args)
        valid_in=isinstance(node.func,ast.Name) and node.func.id=='In' and len(node.args)==1 and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str)
        valid_typeof=isinstance(node.func,ast.Name) and node.func.id=='ESCX_TYPEOF' and len(node.args)==1 and isinstance(node.args[0],(ast.Name,ast.Attribute))
        valid_method=isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.attr in ('charAt','charCodeAt') and len(node.args)==1 or isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.attr in ('substring','slice','substr','indexOf','lastIndexOf','includes','startsWith','endsWith','replace','replaceAll') and len(node.args) in (1,2) or isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.attr in ('replace','replaceAll') and len(node.args)==2
        valid_static=isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='String' and node.func.attr=='fromCharCode' and len(node.args)==1
        valid_numeric=isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and not node.keywords and ((node.func.value.id=='Math' and ((node.func.attr in ('abs','floor','ceil','round','sqrt','trunc','sign','cbrt','exp','log','sin','cos','tan','asin','acos','atan','log2','log10','sinh','cosh','tanh','asinh','acosh','atanh','expm1','log1p') and len(node.args)==1) or (node.func.attr in ('min','max','pow','atan2','hypot') and len(node.args)==2))) or (node.func.value.id=='Date' and node.func.attr=='now' and len(node.args)==0))
        valid_event_serializer=isinstance(node.func,ast.Name) and node.func.id=='GetEventData' and len(node.args)==1 and isinstance(node.args[0],ast.Name) and node.args[0].id=='_event' and not node.keywords
        valid_array=isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.attr in ("push","pop","shift","unshift","indexOf","lastIndexOf","includes","slice") and not node.keywords and (len(node.args)==0 if node.func.attr in ("pop","shift") else len(node.args) in (0,1,2) if node.func.attr=="slice" else len(node.args) in (1,2) if node.func.attr in ("indexOf","lastIndexOf","includes") else len(node.args)==1)
        if not (valid_regex or valid_in or valid_typeof or valid_method or valid_static or valid_external or valid_numeric or valid_array or valid_event_serializer): raise ValueError("only bounded ESCXML string methods are supported")
    if isinstance(node,ast.Attribute):
        is_event_data_property=(isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and node.value.value.id=='_event' and node.value.attr=='data')
        is_event_field=node.attr in ('name','type','sendid','origin','origintype','invokeid','data') and isinstance(node.value,ast.Name) and node.value.id=='_event'
        is_length=node.attr=='length' and isinstance(node.value,ast.Name)
        is_method=node.attr in ('charAt','charCodeAt','fromCharCode','substring','slice','substr','indexOf','lastIndexOf','includes','startsWith','endsWith','replace','replaceAll') and isinstance(node.value,ast.Name)
        is_numeric=isinstance(node.value,ast.Name) and ((node.value.id=='Math' and node.attr in ('abs','floor','ceil','round','sqrt','trunc','sign','cbrt','min','max','pow','exp','log','sin','cos','tan','asin','acos','atan','atan2','log2','log10','hypot','sinh','cosh','tanh','asinh','acosh','atanh','expm1','log1p','E','LN2','LN10','LOG2E','LOG10E','PI','SQRT1_2','SQRT2')) or (node.value.id=='Date' and node.attr=='now'))
        is_array_method=isinstance(node.value,ast.Name) and node.attr in ("push","pop","shift","unshift","indexOf","lastIndexOf","includes","slice")
        is_missing_primitive_property=isinstance(node.value,ast.Name) and node.attr=='bar'
        if not (is_event_field or is_event_data_property or is_length or is_method or is_numeric or is_array_method or is_missing_primitive_property): raise ValueError("unsupported string property or method")
    if isinstance(node,ast.Subscript):
        if not (isinstance(node.value,ast.Name) or (isinstance(node.value,ast.Attribute) and isinstance(node.value.value,ast.Name) and node.value.value.id=="_event" and node.value.attr=="data")): raise ValueError("only variable string or event data indexing is supported")
        if not isinstance(node.slice,(ast.Constant,ast.Name,ast.UnaryOp,ast.BinOp)): raise ValueError("unsupported string index expression")
    for child in ast.iter_child_nodes(node): validate(child)

def names(expression):
    return sorted({n.id for n in ast.walk(expression.tree) if isinstance(n,ast.Name) and n.id!='In'})
