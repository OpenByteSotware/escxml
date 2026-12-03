import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage117_w3c_parallel_done'
class Stage117Tests(unittest.TestCase):
 def test_parallel_done_after_all_regions_native_generated_main_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage117_w3c_parallel_done.scxml'),out,Options());g=out/'stage117_w3c_parallel_done'
   header=(g/'stage117_w3c_parallel_done_machine.h').read_text(encoding='ascii');code=(g/'stage117_w3c_parallel_done_machine.c').read_text(encoding='ascii')
   self.assertIn('STAGE117_W3C_PARALLEL_DONE_EVENT_DONE_STATE_P',header);self.assertIn('STAGE117_W3C_PARALLEL_DONE_EVENT_DONE_STATE_LEFT',header);self.assertIn('STAGE117_W3C_PARALLEL_DONE_EVENT_DONE_STATE_RIGHT',header)
   self.assertIn('ESCX_StateMachineGetFinalState',(g/'main.c').read_text(encoding='ascii'))
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage117_w3c_parallel_done_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_570(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  row=next(r for r in rows if r['assertion_id']=='570');self.assertEqual('PASS-ADAPTED',row['disposition']);self.assertIn('conformance/w3c/official',row['evidence']);# test_stage117.py',row['evidence'])
if __name__=='__main__':unittest.main()
