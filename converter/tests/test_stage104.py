import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage104_utf16'
class Stage104Tests(unittest.TestCase):
 def test_unicode_utf16_code_units_concat_equality_truthiness_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage104_utf16.scxml'),out,Options());g=out/'stage104_utf16'
   h=(g/'stage104_utf16_machine.h').read_text();code=(g/'stage104_utf16_machine.c').read_text()
   self.assertIn('ESCX_UINT16_T string_data[4][ESCX_VALUE_STRING_CAPACITY]',h)
   self.assertIn('0xD83DU, 0xDE00U',code)
   self.assertIn('0x00E9U',code)
   ir=json.loads((g/'stage104_utf16_generated.ir.json').read_text());self.assertIn('Hi 😀é',str(ir))
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage104_utf16_machine.h"
int main(void){ESCX_StateMachine m;stage104_utf16_Storage s;stage104_utf16_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage104_utf16_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.values[STAGE104_UTF16_DATA_GREETING].string_length!=5U)return 3;if(c.values[STAGE104_UTF16_DATA_GREETING].string_value[3]!=0xD83DU)return 4;if(c.values[STAGE104_UTF16_DATA_GREETING].string_value[4]!=0xDE00U)return 5;if(c.values[STAGE104_UTF16_DATA_MESSAGE].string_length!=6U)return 6;if(c.values[STAGE104_UTF16_DATA_MESSAGE].string_value[5]!=0x00E9U)return 7;if(c.data[STAGE104_UTF16_DATA_RESULT]!=11.0)return 8;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 9;return 0;}
''')
   src=[str(g/'stage104_utf16_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_runtime_utf8_decoder_rejects_invalid_scalars(self):
  text=(ROOT.parent/'include'/'ESCXValue.h').read_text();self.assertIn('c>0x10FFFFUL',text);self.assertIn('c>=0xD800UL&&c<=0xDFFFUL',text)
if __name__=='__main__':unittest.main()
