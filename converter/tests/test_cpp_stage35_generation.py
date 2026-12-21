import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage35(unittest.TestCase):
 def test_script_and_in(self):
  with tempfile.TemporaryDirectory() as tmp:
   name='cpp_stage35_script_in'
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage35_script_in_pass_fail.scxml'),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
   g=Path(tmp)/name;exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
 def test_conversion_batch(self):
  with tempfile.TemporaryDirectory() as tmp:
   for n in (96,97,98,99,100,101,102,103,104,105,107,108,109,111):
    with self.subTest(stage=n):
     fixture=next((ROOT/'converter/tests/fixtures').glob('stage%d_*.scxml'%n))
     subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(fixture),'--backend','cpp','--output',tmp,'--name','stage%d'%n],check=True,capture_output=True)
