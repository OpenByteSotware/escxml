"""Restricted, language-neutral SCXML expression parser for the embedded profile."""
import ast, re
from dataclasses import dataclass

@dataclass(frozen=True)
class Expression:
    source: str
    tree: object

def _normalize(text):
    text=re.sub(r'\btrue\b','True',text,flags=re.I)
    text=re.sub(r'\bfalse\b','False',text,flags=re.I)
    text=re.sub(r'\bundefined\b','None',text,flags=re.I)
    text=re.sub(r'\bnull\b','ESCX_NULL',text,flags=re.I)
    text=text.replace('===',' is ').replace('!==',' is not ')
    text=text.replace('&&',' and ').replace('||',' or ')
    text=re.sub(r'!(?!=)', ' not ', text)
    return text.strip()

def parse_expression(text):
    tree=ast.parse(_normalize(text),mode='eval').body
    validate(tree)
    return Expression(text,tree)

def validate(node):
    allowed=(ast.Constant,ast.Name,ast.Attribute,ast.Subscript,ast.UnaryOp,ast.BinOp,ast.BoolOp,ast.Compare,ast.Call,
             ast.Add,ast.Sub,ast.Mult,ast.Div,ast.FloorDiv,ast.Mod,ast.USub,ast.UAdd,ast.Not,
             ast.Load,ast.And,ast.Or,ast.Eq,ast.NotEq,ast.Is,ast.IsNot,ast.Lt,ast.LtE,ast.Gt,ast.GtE)
    if not isinstance(node,allowed): raise ValueError("unsupported expression construct: %s"%type(node).__name__)
    if isinstance(node,ast.Constant) and node.value is not None and not isinstance(node.value,(bool,int,float,str)): raise ValueError("unsupported literal")
    if isinstance(node,ast.Call):
        if not isinstance(node.func,ast.Name) or node.func.id!='In' or len(node.args)!=1 or not isinstance(node.args[0],ast.Constant) or not isinstance(node.args[0].value,str): raise ValueError("only In('stateId') is supported")
    if isinstance(node,ast.Attribute):
        if node.attr != 'length' or not isinstance(node.value,ast.Name): raise ValueError("only string .length is supported")
    if isinstance(node,ast.Subscript):
        if not isinstance(node.value,ast.Name): raise ValueError("only variable string indexing is supported")
        if not isinstance(node.slice,(ast.Constant,ast.Name,ast.UnaryOp,ast.BinOp)): raise ValueError("unsupported string index expression")
    for child in ast.iter_child_nodes(node): validate(child)

def names(expression):
    return sorted({n.id for n in ast.walk(expression.tree) if isinstance(n,ast.Name) and n.id!='In'})
