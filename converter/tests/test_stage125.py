import csv,re,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage125_w3c_history'
class Stage125Tests(unittest.TestCase):
 def generate(self,d):
  out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage125_w3c_history.scxml'),out,Options());return out/'stage125_w3c_history'
 def test_generated_history_maps_are_exact_recursive_closures(self):
  with tempfile.TemporaryDirectory() as d:
   g=self.generate(d);code=(g/'stage125_w3c_history_machine.c').read_text(encoding='ascii')
   self.assertIn('ESCX_STATE_HISTORY_SHALLOW',code);self.assertIn('ESCX_STATE_HISTORY_DEEP',code);self.assertIn('stage125_w3c_history_history_map',code)
   counts=re.search(r'stage125_w3c_history_history_count\[2\] = \{ ([^}]+) \}',code).group(1)
   self.assertEqual('2, 4',counts)
 def test_unvisited_shallow_deep_restore_and_pseudo_state_inactive_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   g=self.generate(d);runner=Path(d)/'runner.c';runner.write_text('''#include "stage125_w3c_history_machine.h"
int main(void){ESCX_StateMachine m;stage125_w3c_history_Storage s;stage125_w3c_history_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage125_w3c_history_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)STAGE125_W3C_HISTORY_STATE_PASS)return 3;if(c.data[STAGE125_W3C_HISTORY_DATA_DEFAULTORDER]!=12.0)return 4;if(c.data[STAGE125_W3C_HISTORY_DATA_SHALLOWRESTORED]!=2.0)return 5;if(c.data[STAGE125_W3C_HISTORY_DATA_DEEPRESTORED]!=2.0)return 6;if(ESCX_StateMachineIsInState(&m,(ESCX_BYTE_T)STAGE125_W3C_HISTORY_STATE_SHALLOWHISTORY)!=ESCX_FALSE)return 7;if(ESCX_StateMachineIsInState(&m,(ESCX_BYTE_T)STAGE125_W3C_HISTORY_STATE_DEEPHISTORY)!=ESCX_FALSE)return 8;return 0;}
''')
   exe=Path(d)/'run';src=[str(runner),str(g/'stage125_w3c_history_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_history_cluster(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  for assertion in ('387','388','579','580'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('PASS-ADAPTED',row['disposition']);self.assertIn('conformance/w3c/official',row['evidence'])
if __name__=='__main__':unittest.main()
