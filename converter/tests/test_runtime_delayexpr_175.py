import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class DelayExpr175(unittest.TestCase):
 def test_current_assignment_and_fractional_seconds(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test175.scxml'),'--backend','c','--output',output,'--name','w3c_test175_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   text=(Path(output)/'test175/w3c_test175_pass_machine.c').read_text()
   self.assertIn('1000UL',text)
   self.assertIn('500UL',text)
