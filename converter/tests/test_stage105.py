import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage105_string_index_length'
class Stage105Tests(unittest.TestCase):
 def test_expression_ir_supports_length_and_index(self):
  import ast
  self.assertIsInstance(parse_expression('text.length').tree,ast.Attribute)
  self.assertIsInstance(parse_expression('text[2]').tree,ast.Subscript)
 def test_utf16_index_length_and_out_of_range_undefined_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage105_string_index_length.scxml'),out,Options());g=out/'stage105_string_index_length'
   code=(g/'stage105_string_index_length_machine.c').read_text();self.assertIn('ESCX_ValueStringLength',code);self.assertIn('ESCX_ValueStringAt',code)
   ir=json.loads((g/'stage105_string_index_length_generated.ir.json').read_text());shown=str(ir);self.assertIn("'kind': 'property'",shown);self.assertIn("'kind': 'index'",shown)
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage105_string_index_length_machine.h"
int main(void){ESCX_StateMachine m;stage105_string_index_length_Storage s;stage105_string_index_length_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage105_string_index_length_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE105_STRING_INDEX_LENGTH_DATA_LENGTH]!=4.0)return 3;if(c.values[STAGE105_STRING_INDEX_LENGTH_DATA_HIGH].type!=ESCX_VALUE_STRING||c.values[STAGE105_STRING_INDEX_LENGTH_DATA_HIGH].string_value[0]!=0xD83DU)return 4;if(c.values[STAGE105_STRING_INDEX_LENGTH_DATA_LOW].type!=ESCX_VALUE_STRING||c.values[STAGE105_STRING_INDEX_LENGTH_DATA_LOW].string_value[0]!=0xDE00U)return 5;if(c.values[STAGE105_STRING_INDEX_LENGTH_DATA_MISSING].type!=ESCX_VALUE_UNDEFINED)return 6;if(c.data[STAGE105_STRING_INDEX_LENGTH_DATA_RESULT]!=1111.0)return 7;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 8;return 0;}
''')
   src=[str(g/'stage105_string_index_length_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
