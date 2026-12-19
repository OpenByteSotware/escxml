import subprocess,sys,tempfile,unittest
from pathlib import Path
class SeparateBlocks(unittest.TestCase):
 def test_both_boundaries(self):
  root=Path(__file__).resolve().parents[2]
  for name in ('separate_onentry_blocks_pass_fail','separate_onexit_blocks_pass_fail'):
   with self.subTest(name=name),tempfile.TemporaryDirectory() as tmp:
    fixture=Path(__file__).parent/'fixtures'/(name+'.scxml')
    subprocess.run([sys.executable,str(root/'converter/escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name',name,'--explicit-final','pass'],check=True)
    source=(Path(tmp)/name/(name+'_machine.c')).read_text()
    self.assertIn('goto escx_block_end_',source)
    self.assertIn('ESCX_StateMachineReportSendError(m,ESCX_ERROR_EXECUTION',source)
if __name__=='__main__':unittest.main()
