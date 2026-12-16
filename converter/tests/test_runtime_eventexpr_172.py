import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class EventExpression(unittest.TestCase):
 def test_runtime_bound_event_name(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test172.scxml'),'--backend','c','--output',output,'--name','w3c_test172_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   text=(Path(output)/'test172/w3c_test172_pass_machine.c').read_text()
   self.assertIn('escx_request.event_id=escx_event',text)
