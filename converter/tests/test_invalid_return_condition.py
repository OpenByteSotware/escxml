import subprocess,sys,tempfile,unittest
from pathlib import Path
class InvalidReturnCondition(unittest.TestCase):
 def test_error_is_queued_before_raised_event(self):
  root=Path(__file__).resolve().parents[2]
  fixture=Path(__file__).parent/'fixtures'/'invalid_return_condition_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','invalid_return_condition_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'invalid_return_condition_pass_fail_machine.c').read_text()
   self.assertIn('ESCX_StateMachineRaiseInternal(m,(ESCX_BYTE_T)',source)
   self.assertNotIn('/* unbound datamodel name: condition disabled */',source)
if __name__=='__main__':unittest.main()
