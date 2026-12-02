import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage106_string_methods'
class Stage106Tests(unittest.TestCase):
 def test_method_ast_and_portable_ir(self):
  import ast
  for expression in ('text.charAt(0)','text.charCodeAt(0)','String.fromCharCode(65)'):
   self.assertIsInstance(parse_expression(expression).tree,ast.Call)
 def test_char_methods_codes_and_from_char_code_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage106_string_methods.scxml'),out,Options());g=out/'stage106_string_methods'
   code=(g/'stage106_string_methods_machine.c').read_text();self.assertIn('ESCX_ValueStringCharAt',code);self.assertIn('ESCX_ValueStringCharCodeAt',code);self.assertIn('ESCX_ValueStringFromCharCode',code)
   ir=json.loads((g/'stage106_string_methods_generated.ir.json').read_text());methods=[x.get('expression_ir',{}).get('method') for x in ir['operations']];self.assertIn('charAt',methods);self.assertIn('charCodeAt',methods);self.assertIn('fromCharCode',methods)
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage106_string_methods_machine.h"
int main(void){ESCX_StateMachine m;stage106_string_methods_Storage s;stage106_string_methods_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage106_string_methods_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.values[STAGE106_STRING_METHODS_DATA_FIRST].string_value[0]!=0x0041U)return 3;if(c.values[STAGE106_STRING_METHODS_DATA_HIGH].string_value[0]!=0xD83DU)return 4;if(c.values[STAGE106_STRING_METHODS_DATA_EMPTY].type!=ESCX_VALUE_STRING||c.values[STAGE106_STRING_METHODS_DATA_EMPTY].string_length!=0U)return 5;if(c.values[STAGE106_STRING_METHODS_DATA_MADE].string_value[0]!=0x005AU)return 6;if(c.data[STAGE106_STRING_METHODS_DATA_CODE]!=90.0)return 7;if(c.data[STAGE106_STRING_METHODS_DATA_MISSINGCODE]==c.data[STAGE106_STRING_METHODS_DATA_MISSINGCODE])return 8;if(c.data[STAGE106_STRING_METHODS_DATA_RESULT]!=111111.0)return 9;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 10;return 0;}
''')
   src=[str(g/'stage106_string_methods_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
