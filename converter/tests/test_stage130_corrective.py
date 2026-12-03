import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class O:
 def __init__(self,name):self.name=name
class T(unittest.TestCase):
 def emit(self,d,name,xml):
  p=Path(d)/(name+'.scxml');p.write_text(xml);out=Path(d)/'g';get('c').emit(parse_file(p),out,O(name));return out/name
 def build_run(self,g,name):
  exe=g.parent.parent/name;src=[str(g/'main.c'),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);return subprocess.run([str(exe)],capture_output=True,text=True)
 def test_automatic_verdict_requires_pass(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  base='<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><transition target="%s"/></state><final id="pass"/><final id="fail"/></scxml>'
  with tempfile.TemporaryDirectory() as d:
   gp=self.emit(d,'auto_pass',base%'pass');gf=self.emit(d,'auto_fail',base%'fail');self.assertIn('!= (ESCX_BYTE_T)AUTO_PASS_STATE_PASS',(gp/'main.c').read_text());self.assertEqual(0,self.build_run(gp,'auto_pass').returncode);r=self.build_run(gf,'auto_fail');self.assertNotEqual(0,r.returncode);self.assertIn('final state fail',r.stderr)
 def test_external_event_machine_only_rejects_fail(self):
  xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="wait"><state id="wait"><transition event="go" target="pass"/></state><final id="pass"/><final id="fail"/></scxml>'
  with tempfile.TemporaryDirectory() as d:
   g=self.emit(d,'external_wait',xml);main=(g/'main.c').read_text();self.assertNotIn('STATE_PASS)',main);self.assertIn('== (ESCX_BYTE_T)EXTERNAL_WAIT_STATE_FAIL',main)
 def test_guarded_external_wait_is_not_misclassified(self):
  xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="wait"><state id="wait"><transition cond="ready" target="pass"/><transition event="go" target="fail"/></state><final id="pass"/><final id="fail"/></scxml>'
  with tempfile.TemporaryDirectory() as d:
   g=self.emit(d,'guard_wait',xml);main=(g/'main.c').read_text();self.assertNotIn('STATE_PASS)',main);self.assertIn('STATE_FAIL',main)
if __name__=='__main__':unittest.main()
