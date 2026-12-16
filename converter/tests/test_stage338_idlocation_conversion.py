import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InvokeIdLocation(unittest.TestCase):
 def test_inline_invoke_with_declared_idlocation_converts(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test338.scxml'),'--backend','c','--output',output,'--name','w3c_test338_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   self.assertTrue((Path(output)/'test338/w3c_test338_pass_machine.c').exists())
