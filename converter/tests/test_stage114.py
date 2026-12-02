import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage114_w3c_executable_error'
class Stage114Tests(unittest.TestCase):
 def test_executable_document_order_and_abort_after_error_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage114_w3c_executable_error.scxml'),out,Options());g=out/'stage114_w3c_executable_error'
   code=(g/'stage114_w3c_executable_error_machine.c').read_text(encoding='ascii')
   first=code.index('ESCX_ValueNumber(158.0)'); failed=code.index('stage114_w3c_executable_error_builtin_execute'); last=code.index('ESCX_ValueNumber(999.0)')
   self.assertLess(first,last);self.assertIn('if(r!=(int)ESCX_STATUS_PROCESSED)return r;',code)
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage114_w3c_executable_error_machine.h"
static int execute(ESCX_StateMachine* m,ESCX_UINT16_T id,void* u){(void)m;(void)id;(void)u;return (int)ESCX_STATUS_CALLBACK_FAILED;}
int main(void){ESCX_StateMachine m;stage114_w3c_executable_error_Storage s;stage114_w3c_executable_error_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=execute;r=stage114_w3c_executable_error_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE114_W3C_EXECUTABLE_ERROR_DATA_RESULT]!=159.0)return 3;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 4;if(ESCX_StateMachineGetLastError(&m)!=ESCX_ERROR_EXECUTION)return 5;return 0;}
''',encoding='ascii')
   src=[str(g/'stage114_w3c_executable_error_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'run'
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(runner)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_manifest_tracks_158_and_159(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('158','159'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage114.py',row['evidence'])
if __name__=='__main__':unittest.main()
