"""Bounded recognizer for Test230a-style ECMAScript event serialization functions.

This is a compiler front-end descriptor, not a runtime implementation. Unsupported
function bodies are rejected instead of silently evaluating to a wrong value.
"""
import re
from dataclasses import dataclass

FIELDS = ('name', 'type', 'sendid', 'origin', 'origintype', 'invokeid', 'data')
IDENT = r'[A-Za-z_$][A-Za-z0-9_$]*'

@dataclass(frozen=True)
class EventSerializer:
    name: str
    parameter: str
    fields: tuple
    separator: str


def parse_event_serializer(name, source):
    """Recognize a bounded array-push/event-field/join function exactly.

    Rejects arbitrary statements, recursion and dynamic code. The result can be
    lowered to a fixed-size C90 callback by a backend that supports event values.
    """
    if not re.fullmatch(IDENT, name):
        raise ValueError('ESCX2301: invalid function identifier')
    m = re.fullmatch(r'\s*function\s*\(\s*('+IDENT+r')\s*\)\s*\{(.*)\}\s*', source, re.S)
    if not m:
        raise ValueError('ESCX2301: unsupported function declaration')
    param, body = m.groups()
    head = re.match(r'\s*var\s+('+IDENT+r')\s*=\s*\[\s*\]\s*;', body)
    if not head:
        raise ValueError('ESCX2302: expected bounded local array')
    array = head.group(1)
    rest = body[head.end():]
    push = re.compile(r'\s*'+re.escape(array)+r'\.push\(\s*([\'\"])([A-Za-z]+)=\1\s*\+\s*'+re.escape(param)+r'\.('+IDENT+r')\s*\)\s*;')
    fields = []
    while True:
        item = push.match(rest)
        if not item:
            break
        label, field = item.group(2), item.group(3)
        if label != field or field not in FIELDS or field in fields:
            raise ValueError('ESCX2303: unsupported event field serialization')
        fields.append(field)
        rest = rest[item.end():]
    tail = re.fullmatch(r'\s*return\s+'+re.escape(array)+r'\.join\(\s*([\'\"])(.*?)\1\s*\)\s*;?\s*', rest, re.S)
    if not tail or not fields or len(tail.group(2)) > 16:
        raise ValueError('ESCX2304: unsupported return or join separator')
    return EventSerializer(name, param, tuple(fields), tail.group(2))
