from .ir_json import IRJsonBackend
from .analysis_json import AnalysisJsonBackend
from .c import CBackend
_BACKENDS={backend.name:backend for backend in (IRJsonBackend(),AnalysisJsonBackend(),CBackend())}
def names(): return tuple(sorted(_BACKENDS))
def get(name):
    try: return _BACKENDS[name]
    except KeyError: raise ValueError("unknown backend '%s'; available: %s"%(name,", ".join(names())))
