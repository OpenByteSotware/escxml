import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.analyze import analyze
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class CorrectiveTests(unittest.TestCase):
 def build_run(self,fixture,name):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(fixture),out,Options(name));g=out/fixture.stem;exe=Path(d)/name
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(g/'main.c'),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]+(['-lm'] if 'stage118' in name else [])+['-o',str(exe)]
   b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_stage118_generated_main_runs_without_host_callback(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  self.build_run(ROOT/'tests/fixtures/stage118_w3c_donedata.scxml','stage118_w3c_donedata')
 def test_parallel_target_entry_plan_has_complete_initial_closure(self):
  m=parse_file(ROOT/'tests/fixtures/structural.scxml');a=analyze(m);t=a.transitions[0]
  self.assertEqual(['work','left','right','leftDone','rightDone'],[a.states[i].id for i in t.entry_indices])
 def test_structural_generated_main_initializes(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/structural.scxml'),out,Options('structural'));g=out/'structural'
   runner=Path(d)/'runner.c';runner.write_text('#include "structural_machine.h"\nstatic int cond(ESCX_StateMachine*m,ESCX_UINT16_T i,void*u){(void)m;(void)i;(void)u;return 0;} static int exec(ESCX_StateMachine*m,ESCX_UINT16_T i,void*u){(void)m;(void)i;(void)u;return (int)ESCX_STATUS_PROCESSED;} int main(void){ESCX_StateMachine m;structural_Storage s;structural_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=cond;c.execute=exec;r=structural_initialize(&m,&s,&c);return r==ESCX_STATUS_PROCESSED?0:(int)r;}\n')
   exe=Path(d)/'x';cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(runner),str(g/'structural_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]+['-o',str(exe)]
   b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_structural_generated_main_runs_without_log_callback(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  self.build_run(ROOT/'tests/fixtures/structural.scxml','structural')
if __name__=='__main__':unittest.main()
