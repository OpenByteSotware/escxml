import json
from .base import Backend
from ..analyze import analyze
class AnalysisJsonBackend(Backend):
    name="analysis-json"
    def emit(self,machine,output,options):
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(analyze(machine).to_dict(),indent=2,sort_keys=True)+"\n",encoding="utf-8")
