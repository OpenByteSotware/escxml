import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage99_number'
class Stage99Tests(unittest.TestCase):
 def test_number_ir_and_native_c90(self):
  if not shutil.which('gcc'): self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage99_number.scxml'),out,Options());g=out/'stage99_number'
   code=(g/'stage99_number_machine.c').read_text();self.assertIn('ESCX_NumberRemainder',code);self.assertIn('ESCX_NumberDivide',code)
   ir=json.loads((g/'stage99_number_generated.ir.json').read_text());self.assertEqual('TaggedValue',ir['datamodel']['value_type'])
   runner=Path(d)/'runner.c';runner.write_text('''#include "stage99_number_machine.h"
int main(void){ESCX_StateMachine m;stage99_number_Storage s;stage99_number_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage99_number_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[0]!=3.5)return 3;if(c.data[1]!=1.0)return 4;if(c.data[2]!=-1.0)return 5;if(c.data[3]==c.data[3])return 6;return 0;}
''')
   src=[str(g/'stage99_number_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+src+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
