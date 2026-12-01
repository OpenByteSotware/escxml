import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage90_history_default_content'
class Stage90Tests(unittest.TestCase):
 def generate(self,d):
  out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage90_history_default_content.scxml'),out,Options());return out/'stage90_history_default_content'
 def test_history_default_content_is_lowered_and_wired(self):
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d); code=(out/'stage90_history_default_content_machine.c').read_text(encoding='ascii')
   self.assertIn('stage90_history_default_content_history_default_action_2',code)
   self.assertIn('ctx->data[0U]=(ctx->data[0U] + 1L)',code)
   rows=code[code.index('stage90_history_default_content_states'):code.index('stage90_history_default_content_state_base')]
   self.assertIn('stage90_history_default_content_history_default_action_2',rows)
   ir=json.loads((out/'stage90_history_default_content_generated.ir.json').read_text())
   self.assertTrue(any(op['kind']=='assign' for op in ir['operations']))
 def test_generated_c90_executes_unvisited_history_default_content(self):
  if shutil.which('gcc') is None:self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d); runner=Path(d)/'runner.c'; exe=Path(d)/'machine'
   runner.write_text('#include "stage90_history_default_content_machine.h"\nint main(void){ESCX_StateMachine m;stage90_history_default_content_Storage s;stage90_history_default_content_Context c;ESCX_ProcessStatus r;c.user_context=(void*)0;c.condition=(stage90_history_default_content_ConditionCallback)0;c.execute=(stage90_history_default_content_ExecutableCallback)0;r=stage90_history_default_content_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE90_HISTORY_DEFAULT_CONTENT_EVENT_GO,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 3;if(c.data[0U]!=1L){(void)r;return 4;}if(ESCX_StateMachineIsInState(&m,(ESCX_BYTE_T)STAGE90_HISTORY_DEFAULT_CONTENT_STATE_CHILD)==ESCX_FALSE)return 5;return 0;}\n',encoding='ascii')
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(runner),str(out/'stage90_history_default_content_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
   built=subprocess.run(cmd,capture_output=True,text=True,check=False);self.assertEqual(0,built.returncode,built.stderr);self.assertNotIn('stage90_history_default_content_machine.c:',built.stderr);self.assertEqual(0,subprocess.run([str(exe)],check=False).returncode)
if __name__=='__main__':unittest.main()
