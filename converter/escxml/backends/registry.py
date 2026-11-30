from .ir_json import IRJsonBackend
from .c import CBackend

_BACKENDS = {backend.name: backend for backend in (IRJsonBackend(), CBackend())}

def names():
    return tuple(sorted(_BACKENDS))

def get(name):
    try:
        return _BACKENDS[name]
    except KeyError:
        raise ValueError("unknown backend '%s'; available: %s" % (name, ", ".join(names())))
