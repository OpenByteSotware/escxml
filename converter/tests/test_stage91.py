import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class Stage91Tests(unittest.TestCase):
 def generate(self,folder,name):
  out=Path(folder)/'generated'
  get('c').emit(parse_file(ROOT/'tests/fixtures'/('%s.scxml'%name)),out,Options(name))
  return out/name
 def build_and_run(self,name,send_event=None,expected=0):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d,name)
   runner=Path(d)/'runner.c'; exe=Path(d)/'runner'
   event_call='r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)%s_EVENT_ALARM_NETWORK,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 3;'%name.upper() if send_event else ''
   runner.write_text('#include "%s_machine.h"\nint main(void){ESCX_StateMachine m;%s_Storage s;%s_Context c;ESCX_ProcessStatus r;c.user_context=(void*)0;c.condition=(%s_ConditionCallback)0;c.execute=(%s_ExecutableCallback)0;r=%s_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 10+(int)r;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;%sif(c.data[1U]!=%dL)return 4;return 0;}\n'%(name,name,name,name,name,name,event_call,expected),encoding='ascii')
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(runner),str(out/(name+'_machine.c')),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
   built=subprocess.run(cmd,capture_output=True,text=True)
   self.assertEqual(0,built.returncode,built.stderr)
   result=subprocess.run([str(exe)],capture_output=True,text=True)
   self.assertEqual(0,result.returncode,result.stderr)
 def test_event_guard_falls_back_through_prefix_wildcard_and_ancestry(self):
  self.build_and_run('stage91_guard_fallback',True,11)
 def test_eventless_guard_falls_back_to_ancestor(self):
  self.build_and_run('stage91_eventless_fallback',False,12)
 def test_generated_fast_and_raw_dispatch_use_same_combined_selector(self):
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d,'stage91_guard_fallback'); code=(out/'stage91_guard_fallback_machine.c').read_text()
   self.assertIn('stage91_guard_fallback_fast_slot_selector',code)
   self.assertIn('stage91_guard_fallback_slot_selector',code)
   self.assertIn('stage91_guard_fallback_selector_',code)
if __name__=='__main__':unittest.main()
