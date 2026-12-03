import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage113_w3c_raise_order'
class Stage113Tests(unittest.TestCase):
 def test_raise_fifo_internal_queue_before_external_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage113_w3c_raise_order.scxml'),out,Options());g=out/'stage113_w3c_raise_order'
   code=(g/'stage113_w3c_raise_order_machine.c').read_text(encoding='ascii')
   self.assertEqual(2,code.count('ESCX_StateMachineRaiseInternal'))
   self.assertIn('ESCX_RUNTIME_PROFILE_STRICT_O1',code)
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage113_w3c_raise_order_machine.h"
int main(void){ESCX_StateMachine m;stage113_w3c_raise_order_Storage s;stage113_w3c_raise_order_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage113_w3c_raise_order_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE113_W3C_RAISE_ORDER_DATA_RESULT]!=565.0)return 4;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 5;return 0;}
''',encoding='ascii')
   src=[str(g/'stage113_w3c_raise_order_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'run'
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(runner)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_manifest_tracks_raise_and_internal_queue_order(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('144','421'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('PASS-ADAPTED' if assertion=='144' else 'MAPPED',row['disposition']);self.assertIn('conformance/w3c/official' if assertion=='144' else 'test_stage113.py',row['evidence'])
if __name__=='__main__':unittest.main()
