import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text,DiagnosticError
from escxml.model import Executable
from escxml.backends.registry import get
class Options:name='stage118_w3c_donedata'
class Stage118Tests(unittest.TestCase):
 def test_donedata_payload_on_done_state_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';machine=parse_file(ROOT/'tests/fixtures/stage118_w3c_donedata.scxml');machine.states[0].transitions[0].executable.append(Executable('log',{'label':'verify-donedata'},'',[]));get('c').emit(machine,out,Options());g=out/'stage118_w3c_donedata'
   code=(g/'stage118_w3c_donedata_machine.c').read_text(encoding='ascii');self.assertIn('stage118_w3c_donedata_done_data_',code);self.assertIn('&ctx->values[0U]',code)
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage118_w3c_donedata_machine.h"
static int checked=0;
static int execute(ESCX_StateMachine* m,ESCX_UINT16_T id,void* u){const ESCX_Event* e;ESCX_Value* v;(void)id;(void)u;e=ESCX_StateMachineGetCurrentEvent(m);if(e==(const ESCX_Event*)0||e->data==(void*)0)return (int)ESCX_STATUS_CALLBACK_FAILED;v=(ESCX_Value*)e->data;if(v->type!=ESCX_VALUE_NUMBER||v->number_value!=294.0)return (int)ESCX_STATUS_CALLBACK_FAILED;checked=1;return (int)ESCX_STATUS_PROCESSED;}
int main(void){ESCX_StateMachine m;stage118_w3c_donedata_Storage s;stage118_w3c_donedata_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=execute;r=stage118_w3c_donedata_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(!checked)return 3;if(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)STAGE118_W3C_DONEDATA_STATE_PASS)return 4;return 0;}
''',encoding='ascii')
   exe=Path(d)/'run';src=[str(runner),str(g/'stage118_w3c_donedata_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_rejects_unbounded_donedata_shapes(self):
  xml='<scxml xmlns="http://www.w3.org/2005/07/scxml"><final id="f"><donedata><param name="x" expr="1"/></donedata></final></scxml>'
  with self.assertRaises(DiagnosticError) as e:parse_text(xml)
  self.assertIn('ESCX2294',[d.code for d in e.exception.diagnostics])
 def test_manifest_tracks_294(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  row=next(r for r in rows if r['assertion_id']=='294');self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage118.py',row['evidence'])
if __name__=='__main__':unittest.main()
