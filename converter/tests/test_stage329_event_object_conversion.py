import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class EventObjectConversion(unittest.TestCase):
 def test_event_snapshot_conversion(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test329.scxml'),'--backend','c','--output',output,'--name','w3c_test329_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   text=(Path(output)/'test329/w3c_test329_pass_machine.c').read_text()
   self.assertIn('ESCX_StateMachineGetCurrentEvent',text)
