import subprocess,sys,tempfile,unittest
from pathlib import Path
class SendNamelistParam(unittest.TestCase):
 def test_combined_object_payload(self):
  root=Path(__file__).resolve().parents[2]
  fixture=Path(__file__).parent/'fixtures'/'send_namelist_param_pass_fail.scxml'
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','send_namelist_param_pass_fail','--explicit-final','pass'],check=True)
   source=(Path(tmp)/fixture.stem/'send_namelist_param_pass_fail_machine.c').read_text()
   self.assertIn('send_param_entries[0U]',source)
   self.assertIn('send_param_entries[1U]',source)
   self.assertIn('ESCX_ValueObjectView(ctx->send_param_entries,(ESCX_UINT16_T)2U)',source)
if __name__=='__main__':unittest.main()
