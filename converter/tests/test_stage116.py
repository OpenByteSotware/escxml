import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage116_w3c_done_state'
class Stage116Tests(unittest.TestCase):
 def test_done_state_after_final_onentry_native_generated_main_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage116_w3c_done_state.scxml'),out,Options());g=out/'stage116_w3c_done_state'
   code=(g/'stage116_w3c_done_state_machine.c').read_text(encoding='ascii');header=(g/'stage116_w3c_done_state_machine.h').read_text(encoding='ascii')
   self.assertIn('STAGE116_W3C_DONE_STATE_EVENT_DONE_STATE_OUTER',header)
   runner=Path(d)/'runner.c';runner.write_text('#include \"stage116_w3c_done_state_machine.h\"\nint main(void){ESCX_StateMachine m;stage116_w3c_done_state_Storage s;stage116_w3c_done_state_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage116_w3c_done_state_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE116_W3C_DONE_STATE_DATA_RESULT]==373.0?0:3;}\n',encoding='ascii')
   exe=Path(d)/'run';src=[str(runner),str(g/'stage116_w3c_done_state_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_372(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  row=next(r for r in rows if r['assertion_id']=='372');self.assertEqual('PASS-ADAPTED',row['disposition']);self.assertIn('conformance/w3c/official',row['evidence']);# test_stage116.py',row['evidence'])
if __name__=='__main__':unittest.main()
