import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ArrayTree(unittest.TestCase):
 def test_array_expression(self):
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage28_array_tree_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name','cpp_stage28_array_tree','--explicit-final','pass'],check=True)
   g=Path(tmp)/'cpp_stage28_array_tree';exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_stage28_array_tree.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True,timeout=7)
