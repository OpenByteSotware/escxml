import json
from .base import Backend

class IRJsonBackend(Backend):
    name = "ir-json"
    def emit(self, machine, output, options):
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(machine.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
