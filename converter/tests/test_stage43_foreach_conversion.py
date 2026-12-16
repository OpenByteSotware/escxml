import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ForeachConversion(unittest.TestCase):
 def test_mandatory_150_151_152(self):
  with tempfile.TemporaryDirectory() as output:
   for n in (150,151,152):
    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/f'conformance/w3c/mandatory/Auto/test{n}.scxml'),'--backend','c','--output',output,'--name',f'w3c_test{n}_pass','--explicit-final','pass'],cwd=ROOT,check=True)
    self.assertTrue((Path(output)/f'test{n}'/f'w3c_test{n}_pass_machine.c').is_file())
