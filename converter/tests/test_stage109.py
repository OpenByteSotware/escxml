import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage109_replace'
class T(unittest.TestCase):
 def test_ast(self):
  self.assertIsNotNone(parse_expression("s.replace('a','b')"));self.assertIsNotNone(parse_expression("s.replaceAll('a','b')"))
 def test_native_and_alias_rejection(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';get('c').emit(parse_file(ROOT/'tests/fixtures/stage109_replace.scxml'),out,Options());g=out/'stage109_replace';code=(g/'stage109_replace_machine.c').read_text();self.assertIn('ESCX_ValueStringReplace',code);self.assertIn('ESCX_TRUE',code);self.assertIn('ESCX_FALSE',code)
   r=Path(d)/'r.c';r.write_text('#include "stage109_replace_machine.h"\nint main(void){ESCX_StateMachine m;stage109_replace_Storage s;stage109_replace_Context c;ESCX_ProcessStatus x;c.user_context=0;c.condition=0;c.execute=0;x=stage109_replace_initialize(&m,&s,&c);if(x!=ESCX_STATUS_PROCESSED)return 1;x=ESCX_StateMachineStart(&m);if(x!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE109_REPLACE_DATA_RESULT]==111.0?0:3;}\n')
   src=[str(g/'stage109_replace_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'x';b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(r)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
   xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" datamodel="ecmascript"><datamodel><data id="s" expr="\'aa\'"/></datamodel><state id="x"><onentry><script>s=s.replaceAll(\'a\',\'b\');</script></onentry></state></scxml>'
   source=Path(d)/'alias.scxml';source.write_text(xml)
   with self.assertRaisesRegex(ValueError,'ESCX2099'):get('c').emit(parse_file(source),Path(d)/'aliasout',Options())
if __name__=='__main__':unittest.main()
