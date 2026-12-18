import subprocess,sys,tempfile,unittest
from pathlib import Path
class SendIdlocationOrder(unittest.TestCase):
 def test_idlocation_precedes_send(self):
  root=Path(__file__).resolve().parents[2];fixture=Path(__file__).parent/'fixtures'/'send_idlocation_before_error_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','send_idlocation_before_error_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'send_idlocation_before_error_pass_fail_machine.c').read_text()
   region=source[source.index('static int send_idlocation_before_error_pass_fail_state_entry_0('):]
   self.assertIn('ctx->values[0U]=',region)
   self.assertLess(region.index('ctx->values[0U]='),region.index('r=send_idlocation_before_error_pass_fail_builtin_execute'))
if __name__=='__main__':unittest.main()
