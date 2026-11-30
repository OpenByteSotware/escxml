from .base import Backend

class CBackend(Backend):
    name = "c"
    def emit(self, machine, output, options):
        raise NotImplementedError("C emission begins in Stage 82; Stage 81 establishes the shared IR/backend boundary")
