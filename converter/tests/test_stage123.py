import csv,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class Stage123Tests(unittest.TestCase):
 def build_run(self,fixture,name,runner_text=None):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(fixture),out,Options(name));g=out/fixture.stem
   main=g/'main.c' if runner_text is None else Path(d)/'runner.c'
   if runner_text is not None:main.write_text(runner_text,encoding='ascii')
   exe=Path(d)/'run';src=[str(main),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
   return (g/(name+'_machine.c')).read_text(encoding='ascii'),json.loads((g/(name+'_generated.ir.json')).read_text())
 def test_early_binding_initializes_unentered_state_data_before_first_onentry(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  code,ir=self.build_run(ROOT/'tests/fixtures/stage123_w3c_early_binding.scxml','stage123_w3c_early_binding')
  self.assertIn('ESCX_DATA_BINDING_EARLY',code);self.assertIn('stage123_w3c_early_binding_data_init_1',code)
  self.assertEqual('early',ir['datamodel']['binding']);self.assertEqual('future',ir['datamodel']['variables'][2]['owner_state'])
 def test_late_binding_is_undefined_until_entry_and_initializes_once_before_onentry(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  runner='''#include "stage123_w3c_late_binding_machine.h"
int main(void){ESCX_StateMachine m;stage123_w3c_late_binding_Storage s;stage123_w3c_late_binding_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage123_w3c_late_binding_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;if(c.values[STAGE123_W3C_LATE_BINDING_DATA_FUTUREVALUE].type!=ESCX_VALUE_UNDEFINED)return 2;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 3;if(c.data[STAGE123_W3C_LATE_BINDING_DATA_RESULT]!=282.0)return 4;if(c.data[STAGE123_W3C_LATE_BINDING_DATA_FUTUREVALUE]!=283.0)return 5;if(ESCX_StateMachineIsDataInitialized(&m,(ESCX_BYTE_T)STAGE123_W3C_LATE_BINDING_STATE_FUTURE)==ESCX_FALSE)return 6;return 0;}
'''
  code,ir=self.build_run(ROOT/'tests/fixtures/stage123_w3c_late_binding.scxml','stage123_w3c_late_binding',runner)
  self.assertIn('ESCX_DATA_BINDING_LATE',code);self.assertEqual('late',ir['datamodel']['binding'])
 def test_manifest_tracks_279_and_280(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  for assertion in ('279','280'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage123.py',row['evidence'])
if __name__=='__main__':unittest.main()
