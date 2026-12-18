import subprocess,sys,tempfile,unittest
from pathlib import Path
class InvalidAssignmentEventType(unittest.TestCase):
 def test_platform_error_generated(self):
  root=Path(__file__).resolve().parents[2];fixture=Path(__file__).parent/'fixtures'/'invalid_assignment_event_type_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as temp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',temp,'--name','invalid_assignment_event_type_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(temp)/fixture.stem/'invalid_assignment_event_type_pass_fail_machine.c').read_text()
   self.assertIn('ESCX_StateMachineReportError(m,ESCX_ERROR_EXECUTION,ESCX_STATUS_INVALID_ARGUMENT)',source)
   self.assertIn('ESCX_StateMachineConfigureErrorEvents(m,(ESCX_BYTE_T)',source)
if __name__=='__main__':unittest.main()
