import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class EventDataProperties(unittest.TestCase):
 def test_event_data_properties_convert(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test354.scxml'),'--backend','c','--output',output,'--name','w3c_test354_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   self.assertTrue((Path(output)/'test354/w3c_test354_pass_machine.c').exists())
