import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InternalTargetExpr(unittest.TestCase):
 def test_assignment_before_send(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test173.scxml'),'--backend','c','--output',output,'--name','w3c_test173_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   self.assertIn('ESCX_SEND_TARGET_INTERNAL',(Path(output)/'test173/w3c_test173_pass_machine.c').read_text())
