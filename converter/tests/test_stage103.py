import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text,DiagnosticError
from escxml.backends.registry import get
class Options:name='stage103_strings'
class Stage103Tests(unittest.TestCase):
 def test_string_literals_concatenation_equality_truthiness_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage103_strings.scxml'),out,Options());g=out/'stage103_strings'
   h=(g/'stage103_strings_machine.h').read_text();code=(g/'stage103_strings_machine.c').read_text()
   self.assertIn('ESCX_UINT16_T string_data[4][ESCX_VALUE_STRING_CAPACITY]',h);self.assertIn('ESCX_ValueStringConcat',code);self.assertIn('ESCX_ValueToBoolean',code)
   ir=json.loads((g/'stage103_strings_generated.ir.json').read_text());self.assertIn("'value_type': 'String'",repr(ir))
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage103_strings_machine.h"
int main(void){ESCX_StateMachine m;stage103_strings_Storage s;stage103_strings_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage103_strings_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.values[STAGE103_STRINGS_DATA_NAME].type!=ESCX_VALUE_STRING)return 3;if(c.values[STAGE103_STRINGS_DATA_MESSAGE].type!=ESCX_VALUE_STRING)return 4;if(c.values[STAGE103_STRINGS_DATA_MESSAGE].string_length!=12U)return 5;if(c.values[STAGE103_STRINGS_DATA_MESSAGE].string_value[0]!=0x0048U)return 8;if(c.data[STAGE103_STRINGS_DATA_RESULT]!=11.0)return 6;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 7;return 0;}
''')
   src=[str(g/'stage103_strings_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_unterminated_and_template_strings_rejected(self):
  for script in ["x='unterminated;",'x=`template`;']:
   xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" datamodel="ecmascript"><datamodel><data id="x"/></datamodel><state id="s"><onentry><script>%s</script></onentry></state></scxml>'%script
   with self.assertRaises(DiagnosticError):parse_text(xml)
if __name__=='__main__':unittest.main()
