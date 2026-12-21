import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class CancelTest(unittest.TestCase):
 def test_cancel_before_due(self):
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage7_cancel_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name','cpp_stage7_cancel','--explicit-final','pass'],check=True)
   g=Path(tmp)/'cpp_stage7_cancel';exe=Path(tmp)/'test'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-pthread','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_stage7_cancel.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True,timeout=7)
if __name__=='__main__':unittest.main()
