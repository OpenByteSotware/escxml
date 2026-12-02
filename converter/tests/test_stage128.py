import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text,DiagnosticError
from escxml.backends.registry import get
class O:name='stage128_parent'
class T(unittest.TestCase):
 def test_local_child_generated_and_completes_parent_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';get('c').emit(parse_file(ROOT/'tests/fixtures/stage128_parent.scxml'),out,O());p=out/'stage128_parent';c=out/'stage128_child'
   self.assertTrue((c/'stage128_child_machine.c').is_file());code=(p/'stage128_parent_machine.c').read_text();self.assertIn('ESCX_StateMachineConfigureInvokes',code);self.assertIn('ESCX_StateMachineConfigureInvokeMap',code);self.assertIn('done.invoke.worker',(p/'stage128_parent_generated.ir.json').read_text())
   r=Path(d)/'r.c';r.write_text('#include "stage128_parent_machine.h"\nint main(void){ESCX_StateMachine m;stage128_parent_Storage s;stage128_parent_Context c;ESCX_ProcessStatus x;c.user_context=0;c.condition=0;c.execute=0;x=stage128_parent_initialize(&m,&s,&c);if(x!=ESCX_STATUS_PROCESSED)return 1;x=ESCX_StateMachineStart(&m);if(x!=ESCX_STATUS_PROCESSED)return 2;return ESCX_StateMachineGetFinalState(&m)==STAGE128_PARENT_STATE_PASS?0:3;}\n')
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(p),'-I'+str(c),str(r),str(p/'stage128_parent_machine.c'),str(c/'stage128_child_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]+['-o',str(Path(d)/'x')];b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(Path(d)/'x')]).returncode)
 def test_http_https_and_dynamic_invokes_rejected(self):
  for attrs in ('id="x" src="http://x"','id="x" src="https://x"','id="x" srcexpr="url"'):
   with self.assertRaises(DiagnosticError) as e:parse_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="s"><invoke %s/></state></scxml>'%attrs)
   self.assertIn('ESCX2494',[d.code for d in e.exception.diagnostics])
if __name__=='__main__':unittest.main()
