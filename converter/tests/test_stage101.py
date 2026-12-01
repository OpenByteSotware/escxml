import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage101_tagged_values'
class Stage101Tests(unittest.TestCase):
 def test_tagged_boolean_and_number_storage_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage101_tagged_values.scxml'),out,Options());g=out/'stage101_tagged_values'
   h=(g/'stage101_tagged_values_machine.h').read_text();self.assertIn('ESCX_Value values[3]',h)
   ir=json.loads((g/'stage101_tagged_values_generated.ir.json').read_text());self.assertEqual('TaggedValue',ir['datamodel']['value_type'])
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage101_tagged_values_machine.h"
int main(void){ESCX_StateMachine m;stage101_tagged_values_Storage s;stage101_tagged_values_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage101_tagged_values_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.values[STAGE101_TAGGED_VALUES_DATA_NUMBER].type!=ESCX_VALUE_NUMBER)return 3;if(c.values[STAGE101_TAGGED_VALUES_DATA_FLAG].type!=ESCX_VALUE_BOOLEAN)return 4;if(c.values[STAGE101_TAGGED_VALUES_DATA_FLAG].boolean_value==ESCX_FALSE)return 5;if(c.data[STAGE101_TAGGED_VALUES_DATA_RESULT]!=11.0)return 6;return 0;}
''')
   src=[str(g/'stage101_tagged_values_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
