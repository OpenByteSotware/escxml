import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; CLI=ROOT/'converter/escxmlc.py'; SRC=ROOT/'conformance/w3c/official/ecmascript/test403.scxml'
class T(unittest.TestCase):
 def cli(self,out,final='pass',backend='c'): return subprocess.run([sys.executable,str(CLI),str(SRC),'--backend',backend,'--output',str(out),'--explicit-final',final,'--name','w3c_test403'],capture_output=True,text=True)
 def test_generated_check(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';r=self.cli(out);self.assertEqual(0,r.returncode,r.stderr);m=(out/'test403/main.c').read_text();self.assertIn('W3C_TEST403_STATE_PASS',m);self.assertIn('expected final state pass',m)
 def test_validation(self):
  with tempfile.TemporaryDirectory() as d:
   for x in ('missing','p'):
    r=self.cli(Path(d)/x,x);self.assertEqual(3,r.returncode);self.assertIn('ESCX2694',r.stderr)
   r=self.cli(Path(d)/'x','pass','ir-json');self.assertEqual(2,r.returncode);self.assertIn('only with --backend c',r.stderr)
 def test_native(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   for final,expected in (('pass',0),('fail',1)):
    out=Path(d)/final;r=self.cli(out,final);self.assertEqual(0,r.returncode,r.stderr);g=out/'test403';exe=Path(d)/(final+'.exe');src=[str(g/'main.c'),str(g/'w3c_test403_machine.c')]+[str(ROOT/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);rc=subprocess.run([str(exe)]).returncode;self.assertEqual(expected,0 if rc==0 else 1)
if __name__=='__main__':unittest.main()
