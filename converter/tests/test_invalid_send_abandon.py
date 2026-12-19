import subprocess,sys,tempfile,unittest
from pathlib import Path
class InvalidSendAbandon(unittest.TestCase):
 def test_invalid_send_aborts_following_actions(self):
  root=Path(__file__).resolve().parents[2];fixture=Path(__file__).parent/'fixtures'/'invalid_send_abandon_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','invalid_send_abandon_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'invalid_send_abandon_pass_fail_machine.c').read_text()
   self.assertIn('ESCX_StateMachineReportSendError(m,ESCX_ERROR_EXECUTION',source)
   self.assertIn('return (int)ESCX_STATUS_PROCESSED;',source)
if __name__=='__main__':unittest.main()
