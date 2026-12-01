import json,subprocess,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage98_typed_numeric'
class Stage98Tests(unittest.TestCase):
 def test_typed_ir_and_generated_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage98_typed_numeric.scxml'),out,Options());g=out/'stage98_typed_numeric'
   header=(g/'stage98_typed_numeric_machine.h').read_text();self.assertIn('double data[2]',header)
   ir=json.loads((g/'stage98_typed_numeric_generated.ir.json').read_text());self.assertEqual('TaggedValue',ir['datamodel']['value_type'])
   self.assertEqual('TaggedValue',ir['datamodel']['variables'][0]['value_type'])
   runner=Path(d)/'runner.c';runner.write_text('#include "stage98_typed_numeric_machine.h"\nint main(void){ESCX_StateMachine m;stage98_typed_numeric_Storage s;stage98_typed_numeric_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage98_typed_numeric_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE98_TYPED_NUMERIC_DATA_COUNTER]!=1.75)return 3;if(c.data[STAGE98_TYPED_NUMERIC_DATA_RESULT]!=0.875)return 4;return 0;}\n')
   sources=[str(g/'stage98_typed_numeric_machine.c')]+[str(ROOT.parent/'src'/f) for f in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+sources+['-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
    self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
