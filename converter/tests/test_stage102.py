import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage102_null_undefined_truthiness'
class Stage102Tests(unittest.TestCase):
 def test_null_undefined_truthiness_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage102_null_undefined_truthiness.scxml'),out,Options());g=out/'stage102_null_undefined_truthiness'
   code=(g/'stage102_null_undefined_truthiness_machine.c').read_text();self.assertIn('ESCX_ValueUndefined()',code);self.assertIn('ESCX_ValueNull()',code);self.assertIn('ESCX_ValueToBoolean',code)
   ir=json.loads((g/'stage102_null_undefined_truthiness_generated.ir.json').read_text());self.assertIn('Undefined',str(ir))
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage102_null_undefined_truthiness_machine.h"
int main(void){ESCX_StateMachine m;stage102_null_undefined_truthiness_Storage s;stage102_null_undefined_truthiness_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage102_null_undefined_truthiness_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.values[STAGE102_NULL_UNDEFINED_TRUTHINESS_DATA_MISSING].type!=ESCX_VALUE_UNDEFINED)return 3;if(c.values[STAGE102_NULL_UNDEFINED_TRUTHINESS_DATA_NOTHING].type!=ESCX_VALUE_NULL)return 4;if(c.data[STAGE102_NULL_UNDEFINED_TRUTHINESS_DATA_RESULT]!=1111.0)return 5;return 0;}
''')
   src=[str(g/'stage102_null_undefined_truthiness_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_truthiness_helper_semantics(self):
  text=(ROOT.parent/'include'/'ESCXValue.h').read_text();self.assertIn('ESCX_ValueToBoolean',text);self.assertIn('v.number_value==v.number_value',text)
if __name__=='__main__':unittest.main()
