import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class DoneData294(unittest.TestCase):
 def test_param_object_and_text_content(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test294.scxml'),'--backend','c','--output',output,'--name','w3c_test294_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   text=(Path(output)/'test294/w3c_test294_pass_machine.c').read_text()
   self.assertIn('ESCX_ValueObjectView',text)
   self.assertIn('ESCX_ValueStringCopyUtf8',text)
