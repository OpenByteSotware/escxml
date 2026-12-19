import subprocess,sys,tempfile,unittest
from pathlib import Path
class NonexistentSession(unittest.TestCase):
 def test_communication_error(self):
  root=Path(__file__).resolve().parents[2];fixture=Path(__file__).parent/'fixtures'/'nonexistent_session_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','nonexistent_session_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'nonexistent_session_pass_fail_machine.c').read_text()
   self.assertIn('ESCX_StateMachineReportSendError(m,ESCX_ERROR_COMMUNICATION',source)
if __name__=='__main__':unittest.main()
