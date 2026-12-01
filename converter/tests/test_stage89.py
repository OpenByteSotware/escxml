import json, tempfile, unittest, sys, subprocess, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage89_initial_transition_content'
class Stage89Tests(unittest.TestCase):
 def generate(self,d):
  out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage89_initial_transition_content.scxml'),out,Options());return out/'stage89_initial_transition_content'
 def test_initial_transition_content_is_lowered_and_wired(self):
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d);code=(out/'stage89_initial_transition_content_machine.c').read_text(encoding='ascii')
   self.assertIn('stage89_initial_transition_content_initial_action_0',code)
   self.assertIn('ctx->data[0U]=(ctx->data[0U] + 1L)',code)
   self.assertIn('stage89_initial_transition_content_initial_action_0',code[code.index('stage89_initial_transition_content_states'):])
   state_rows=code[code.index('stage89_initial_transition_content_states'):code.index('stage89_initial_transition_content_state_base')]
   self.assertNotIn(',ESCX_NO_PLAN }',state_rows)
   ir=json.loads((out/'stage89_initial_transition_content_generated.ir.json').read_text())
   self.assertTrue(any(op['kind']=='assign' for op in ir['operations']))
 def test_generated_c90_compiles_links_runs_and_executes_initial_content(self):
  if shutil.which('gcc') is None:self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d);runner=Path(d)/'runner.c';exe=Path(d)/'machine'
   runner.write_text('#include "stage89_initial_transition_content_machine.h"\nint main(void){ESCX_StateMachine m;stage89_initial_transition_content_Storage s;stage89_initial_transition_content_Context c;ESCX_ProcessStatus r;c.user_context=(void*)0;c.condition=(stage89_initial_transition_content_ConditionCallback)0;c.execute=(stage89_initial_transition_content_ExecutableCallback)0;r=stage89_initial_transition_content_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[0U]!=1L)return 3;return 0;}\n',encoding='ascii')
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(runner),str(out/'stage89_initial_transition_content_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
   completed=subprocess.run(cmd,capture_output=True,text=True,check=False);self.assertEqual(0,completed.returncode,completed.stderr);self.assertNotIn('stage89_initial_transition_content_machine.c:',completed.stderr);self.assertEqual(0,subprocess.run([str(exe)],check=False).returncode)
   generated_exe=Path(d)/'generated_main'
   main_cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(out/'main.c'),str(out/'stage89_initial_transition_content_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(generated_exe)]
   generated_build=subprocess.run(main_cmd,capture_output=True,text=True,check=False);self.assertEqual(0,generated_build.returncode,generated_build.stderr);self.assertEqual(0,subprocess.run([str(generated_exe)],check=False).returncode)
if __name__=='__main__':unittest.main()
