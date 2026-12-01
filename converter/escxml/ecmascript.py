"""Portable, deliberately bounded ECMAScript statement lowering.

Only numeric scalar assignments are lowered. No execution of source scripts.
The returned executable nodes are language-neutral assign operations.
"""
import re
from .model import Executable

IDENT = r'[A-Za-z_$][A-Za-z0-9_$]*'
ASSIGN = re.compile(r'^(' + IDENT + r')\s*(=|\+=|-=|\*=|%=)\s*(.+)$', re.S)
INC = re.compile(r'^(' + IDENT + r')\s*(\+\+|--)$')
PRE = re.compile(r'^(\+\+|--)\s*(' + IDENT + r')$')
DECL = re.compile(r'^(?:var|let)\s+(' + IDENT + r')\s*=\s*(.+)$', re.S)

def lower_script(text, location):
    from .expressions import parse_expression
    if re.search(r'[{}]|\b(?:function|class|eval|new|await|yield|import|export|while|for|try|catch|throw|delete)\b', text):
        raise ValueError('ESCX1296: dynamic or control-flow ECMAScript requires a language-specific runtime/adapter')
    result = []
    for raw in text.split(';'):
        statement = raw.strip()
        if not statement: continue
        match = INC.fullmatch(statement) or PRE.fullmatch(statement)
        if match:
            if match.re is PRE: op, name = match.groups()
            else: name, op = match.groups()
            expr = name + (' + 1' if op == '++' else ' - 1')
        else:
            match = DECL.fullmatch(statement)
            if match: name, expr = match.groups()
            else:
                match = ASSIGN.fullmatch(statement)
                if not match: raise ValueError('ESCX1296: unsupported ECMAScript statement: ' + statement)
                name, op, expr = match.groups()
                if op != '=': expr = name + ' ' + op[0] + ' (' + expr + ')'
        parse_expression(expr)
        result.append(Executable('assign', {'location': name, 'expr': expr}, '', [], location))
    return result
