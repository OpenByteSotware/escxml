"""Bounded ECMAScript scalar statement lowering, without executing source code.

This is a deliberately restricted language-neutral IR front end. Unsupported
syntax is rejected rather than being silently translated with different semantics.
"""
import re
from .model import Executable

IDENT = r'[A-Za-z_$][A-Za-z0-9_$]*'
ASSIGN = re.compile(r'^(' + IDENT + r')\s*(=|\+=|-=|\*=|%=)\s*(.+)$', re.S)
INC = re.compile(r'^(' + IDENT + r')\s*(\+\+|--)$')
PRE = re.compile(r'^(\+\+|--)\s*(' + IDENT + r')$')
DECL = re.compile(r'^(?:var|let)\s+(' + IDENT + r')\s*=\s*(.+)$', re.S)
UNSUPPORTED = re.compile(r'\b(?:function|class|eval|new|await|yield|import|export|while|for|try|catch|throw|delete|typeof|instanceof|void|this|const)\b')

def statements(text):
    """Split only on top-level semicolons, rejecting comments and strings.

    Strings are rejected in this scalar-only profile, including embedded
    semicolons, so they cannot accidentally become executable statements.
    """
    result = []
    start = 0
    depth = 0
    index = 0
    while index < len(text):
        ch = text[index]
        if ch in ('"', "'", '`'):
            raise ValueError('ESCX1297: string/template literals require a typed datamodel')
        if text[index:index+2] in ('//', '/*'):
            raise ValueError('ESCX1297: comments require a complete ECMAScript lexer')
        if ch in '{}[]':
            raise ValueError('ESCX1297: object, array and block syntax is not supported')
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth < 0: raise ValueError('ESCX1297: unmatched closing parenthesis')
        elif ch == ';' and depth == 0:
            result.append(text[start:index].strip())
            start = index + 1
        index += 1
    if depth: raise ValueError('ESCX1297: unmatched opening parenthesis')
    result.append(text[start:].strip())
    return [s for s in result if s]

def lower_script(text, location):
    from .expressions import parse_expression
    if UNSUPPORTED.search(text):
        raise ValueError('ESCX1296: unsupported dynamic or control-flow ECMAScript')
    result = []
    for statement in statements(text):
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
        try:
            parse_expression(expr)
        except (SyntaxError, ValueError) as error:
            raise ValueError('ESCX1296: unsupported ECMAScript expression in %s: %s' % (name, error))
        result.append(Executable('assign', {'location': name, 'expr': expr}, '', [], location))
    return result
