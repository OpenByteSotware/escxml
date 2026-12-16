import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class SendParam176(unittest.TestCase):
 def test_current_value_payload(self):
  with tempfile.TemporaryDirectory() as output:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test176.scxml'),'--backend','c','--output',output,'--name','w3c_test176_pass','--explicit-final','pass'],cwd=ROOT,check=True)
   text=(Path(output)/'test176/w3c_test176_pass_machine.c').read_text()
   self.assertIn('send_param_entry.value=ctx->values[0U]',text)
   self.assertIn('ESCX_ValueObjectView(&ctx->send_param_entry,1U)',text)
