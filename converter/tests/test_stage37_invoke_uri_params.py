import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InvokeUriAndParams(unittest.TestCase):
 def test_conversion(self):
  with tempfile.TemporaryDirectory() as output:
   for n in (240,241,242,243,276):
    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/f'conformance/w3c/mandatory/Auto/test{n}.scxml'),'--backend','c','--output',output,'--name',f'w3c_test{n}_pass','--explicit-final','pass'],check=True,cwd=ROOT)
    self.assertTrue((Path(output)/f'test{n}'/f'w3c_test{n}_pass_machine.c').exists())
