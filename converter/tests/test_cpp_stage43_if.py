import subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage43(unittest.TestCase):
 def test_if_elseif_else(self):
  with tempfile.TemporaryDirectory() as d:
   name='cpp_stage43_if'
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage43_if_pass_fail.scxml'),'--backend','cpp','--output',d,'--name',name,'--explicit-final','pass'],check=True)
   g=Path(d)/name;exe=Path(d)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
 def test_microstep_conversion(self):
  with tempfile.TemporaryDirectory() as d:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/stage126_w3c_microstep_order.scxml'),'--backend','cpp','--output',d,'--name','microstep'],check=True)
