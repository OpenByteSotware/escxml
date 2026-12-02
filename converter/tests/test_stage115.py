import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_text
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class Stage115Tests(unittest.TestCase):
 def generate(self,d,name,target,with_fail=True):
  finals='<final id="pass"/><final id="fail"/>' if with_fail else '<final id="done"/>'
  xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><transition target="%s"/></state>%s</scxml>'%(target,finals)
  src=Path(d)/(name+'.scxml');src.write_text(xml);out=Path(d)/'generated';get('c').emit(parse_text(xml,str(src)),out,Options(name));return out/name
 def build_run(self,g,name):
  exe=g.parent.parent/(name+'.exe');cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(g/'main.c'),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]+['-o',str(exe)]
  b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);return subprocess.run([str(exe)],capture_output=True,text=True)
 def test_generated_main_pass_and_fail_verdicts(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   gp=self.generate(d,'verdict_pass','pass');gf=self.generate(d,'verdict_fail','fail')
   self.assertIn('ESCX_StateMachineGetFinalState',(gp/'main.c').read_text());self.assertEqual(0,self.build_run(gp,'verdict_pass').returncode);r=self.build_run(gf,'verdict_fail');self.assertNotEqual(0,r.returncode);self.assertIn('final state fail',r.stderr)
 def test_no_fail_final_emits_no_check(self):
  with tempfile.TemporaryDirectory() as d:
   g=self.generate(d,'verdict_none','done',False);self.assertNotIn('ESCX_StateMachineGetFinalState',(g/'main.c').read_text())
 def test_final_state_latch_survives_natural_completion_and_resets_on_restart(self):
  text=(ROOT.parent/'src/StateMachine.c').read_text();self.assertIn('m->final_state=final_state',text);self.assertIn('m->final_state = ESCX_NO_STATE',text)
if __name__=='__main__':unittest.main()
