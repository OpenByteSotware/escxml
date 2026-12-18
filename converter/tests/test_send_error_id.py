import subprocess,sys,tempfile,unittest
from pathlib import Path
class SendErrorId(unittest.TestCase):
 def test_invalid_target_emits_correlated_error(self):
  root=Path(__file__).resolve().parents[2]
  fixture=Path(__file__).parent/'fixtures'/'send_error_id_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','send_error_id_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'send_error_id_pass_fail_machine.c').read_text()
   self.assertIn('ESCX_StateMachineReportSendError(m,ESCX_ERROR_COMMUNICATION',source)
   self.assertIn('ESCX_StateMachineConfigureErrorEvents(m,ESCX_NO_EVENT,',source)
if __name__=='__main__':unittest.main()
