import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage112_w3c_condition_error'
class Stage112Tests(unittest.TestCase):
 def test_generated_error_event_configuration_and_runtime_false_condition(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage112_w3c_condition_error.scxml'),out,Options());g=out/'stage112_w3c_condition_error'
   code=(g/'stage112_w3c_condition_error_machine.c').read_text(encoding='ascii')
   self.assertIn('ESCX_StateMachineConfigureErrorEvents',code);self.assertIn('STAGE112_W3C_CONDITION_ERROR_EVENT_ERROR_EXECUTION', (g/'stage112_w3c_condition_error_machine.h').read_text())
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage112_w3c_condition_error_machine.h"
static int condition(ESCX_StateMachine* m,ESCX_UINT16_T id,void* u){(void)m;(void)id;(void)u;return -1;}
int main(void){ESCX_StateMachine m;stage112_w3c_condition_error_Storage s;stage112_w3c_condition_error_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=condition;c.execute=0;r=stage112_w3c_condition_error_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE112_W3C_CONDITION_ERROR_DATA_RESULT]!=344.0)return 3;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 4;if(ESCX_StateMachineGetLastError(&m)!=ESCX_ERROR_EXECUTION)return 5;return 0;}
''',encoding='ascii')
   src=[str(g/'stage112_w3c_condition_error_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'run'
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(runner)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_manifest_tracks_309_and_344_as_mapped(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('309','344'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage112.py',row['evidence'])
if __name__=='__main__':unittest.main()
