import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage9(unittest.TestCase):
 def test_idlocation_cancel(self):
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage9_idlocation_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name','cpp_stage9_idlocation','--explicit-final','pass'],check=True)
   g=Path(tmp)/'cpp_stage9_idlocation';exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-pthread','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_stage9_idlocation.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True,timeout=7)
