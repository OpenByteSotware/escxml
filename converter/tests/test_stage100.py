import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options: name='stage100_typed_comparisons'
class Stage100Tests(unittest.TestCase):
 def test_strict_operator_ir_distinct(self):
  import ast
  self.assertIsInstance(parse_expression('true === 1').tree.ops[0],ast.Is)
  self.assertIsInstance(parse_expression('true == 1').tree.ops[0],ast.Eq)
  self.assertIsInstance(parse_expression('false !== 0').tree.ops[0],ast.IsNot)
 def test_generated_native_c90_and_values(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage100_typed_comparisons.scxml'),out,Options());g=out/'stage100_typed_comparisons'
   ir=json.loads((g/'stage100_typed_comparisons_generated.ir.json').read_text())
   ops=str(ir['operations']);self.assertIn('IsNot',ops);self.assertIn('Is',ops)
   runner=Path(d)/'runner.c';runner.write_text('#include "stage100_typed_comparisons_machine.h"\nint main(void){ESCX_StateMachine m;stage100_typed_comparisons_Storage s;stage100_typed_comparisons_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage100_typed_comparisons_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE100_TYPED_COMPARISONS_DATA_RESULT]==111101.0?0:3;}\n')
   sources=[str(g/'stage100_typed_comparisons_machine.c')]+[str(ROOT.parent/'src'/f) for f in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('exe_'+main.stem);cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+sources+['-lm','-o',str(exe)]
    b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
