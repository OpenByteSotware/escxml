import csv,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage133Tests(unittest.TestCase):
 def test_termination_imports_build_and_pass(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  report=json.loads((ROOT/'conformance/results/stage133.json').read_text());self.assertEqual(11,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()));self.assertEqual(['test415','test416'],[r['test_id'] for r in rows[-4:-2]])
 def test_manifest_tracks_lifecycle_batch(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()))
  for n in ('415','416'):self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
 def test_terminal_lifecycle_and_order_native(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  g=ROOT/'generated/test415';runner='''#include "test415_machine.h"\nint main(void){ESCX_StateMachine m;test415_Storage s;test415_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=test415_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[TEST415_DATA_X]!=231.0)return 3;if(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)TEST415_STATE_PASS)return 4;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 5;if(ESCX_StateMachineIsRunning(&m)!=ESCX_FALSE)return 6;if(m.active_atomic_count!=0U||m.internal_queue.count!=0U||m.external_queue.count!=0U)return 7;return 0;}\n'''
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'r.c';p.write_text(runner);exe=Path(d)/'x';src=[str(p),str(g/'test415_machine.c')]+[str(ROOT/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
