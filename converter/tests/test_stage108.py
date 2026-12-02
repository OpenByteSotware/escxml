import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage108_string_search'
class T(unittest.TestCase):
 def test_ast(self):
  for x in ("s.indexOf('x')","s.lastIndexOf('x',2)","s.includes('x')","s.startsWith('x')","s.endsWith('x')"):self.assertIsNotNone(parse_expression(x))
 def test_native(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';get('c').emit(parse_file(ROOT/'tests/fixtures/stage108_string_search.scxml'),out,Options());g=out/'stage108_string_search'
   r=Path(d)/'r.c';r.write_text('#include \"stage108_string_search_machine.h\"\nint main(void){ESCX_StateMachine m;stage108_string_search_Storage s;stage108_string_search_Context c;ESCX_ProcessStatus x;c.user_context=0;c.condition=0;c.execute=0;x=stage108_string_search_initialize(&m,&s,&c);if(x!=ESCX_STATUS_PROCESSED)return 1;x=ESCX_StateMachineStart(&m);if(x!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE108_STRING_SEARCH_DATA_RESULT]==111111.0?0:3;}\n')
   src=[str(g/'stage108_string_search_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'x';b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(r)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
