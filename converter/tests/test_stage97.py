"""Stage 97: fail-closed lexical boundaries and C90 executable conformance."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_text, parse_file, DiagnosticError
from escxml.backends.registry import get
NS='http://www.w3.org/2005/07/scxml'
class Options: name='stage97_ecmascript'
class Stage97Tests(unittest.TestCase):
 def xml(self,script):
  return '<scxml xmlns="%s" datamodel="ecmascript"><datamodel><data id="counter" expr="0"/></datamodel><state id="s"><onentry><script>%s</script></onentry></state></scxml>'%(NS,script)
 def test_reject_lexically_ambiguous_scripts(self):
  for script in ['counter = "a;b";', 'counter = 1; //comment', 'counter = 1 /*comment*/;', 'counter = (1 + 2;', 'counter = [1,2];', 'counter = `x`;', 'counter = 1; }']:
   with self.subTest(script=script):
    with self.assertRaises(DiagnosticError) as error:parse_text(self.xml(script))
    self.assertIn('ESCX1297',[d.code for d in error.exception.diagnostics])
 def test_reject_dynamic_control_flow(self):
  for script in ['counter = eval(1);','while (true) { counter++; }','counter = typeof x;']:
   with self.subTest(script=script):
    with self.assertRaises(DiagnosticError) as error:parse_text(self.xml(script))
    self.assertIn('ESCX1296',[d.code for d in error.exception.diagnostics])
 def test_compound_assignments_preserve_order(self):
  m=parse_text(self.xml('counter = 2; counter *= (3 + 1); counter -= 1; counter++;'))
  nodes=m.states[0].onentry[0].children
  self.assertEqual(['2','counter * ((3 + 1))','counter - (1)','counter + 1'],[n.attributes['expr'] for n in nodes])
 def test_generated_main_and_scalar_values_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   source=Path(d)/'stage97_ecmascript.scxml';source.write_text(self.xml('counter = 2; counter *= (3 + 1); counter -= 1; counter++;'))
   out=Path(d)/'generated';get('c').emit(parse_file(source),out,Options());g=out/'stage97_ecmascript'
   runner=Path(d)/'runner.c';runner.write_text('#include "stage97_ecmascript_machine.h"\nint main(void){ESCX_StateMachine m;stage97_ecmascript_Storage s;stage97_ecmascript_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage97_ecmascript_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE97_ECMASCRIPT_DATA_COUNTER]==8L?0:3;}\n')
   sources=[str(g/'stage97_ecmascript_machine.c')]+[str(ROOT.parent/'src'/f) for f in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   for main in (g/'main.c',runner):
    exe=Path(d)/('run_'+main.stem)
    cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(main)]+sources+['-o',str(exe)]
    result=subprocess.run(cmd,capture_output=True,text=True)
    self.assertEqual(0,result.returncode,result.stderr)
    self.assertEqual(0,subprocess.run([str(exe)],capture_output=True).returncode)
if __name__=='__main__':unittest.main()
