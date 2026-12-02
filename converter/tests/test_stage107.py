import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage107_string_ranges'
class T(unittest.TestCase):
 def test_ast(self):
  for x in ('s.substring(1)','s.substring(1,2)','s.slice(-2)','s.substr(-2,1)'):self.assertIsNotNone(parse_expression(x))
 def test_native(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';get('c').emit(parse_file(ROOT/'tests/fixtures/stage107_string_ranges.scxml'),out,Options());g=out/'stage107_string_ranges';code=(g/'stage107_string_ranges_machine.c').read_text();self.assertIn('ESCX_ValueStringSubstring',code);self.assertIn('ESCX_ValueStringSlice',code);self.assertIn('ESCX_ValueStringSubstr',code)
   r=Path(d)/'r.c';r.write_text('#include "stage107_string_ranges_machine.h"\nint main(void){ESCX_StateMachine m;stage107_string_ranges_Storage s;stage107_string_ranges_Context c;ESCX_ProcessStatus x;c.user_context=0;c.condition=0;c.execute=0;x=stage107_string_ranges_initialize(&m,&s,&c);if(x!=ESCX_STATUS_PROCESSED)return 1;x=ESCX_StateMachineStart(&m);if(x!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE107_STRING_RANGES_DATA_RESULT]==1111.0?0:3;}\n')
   src=[str(g/'stage107_string_ranges_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'x';b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(r)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
