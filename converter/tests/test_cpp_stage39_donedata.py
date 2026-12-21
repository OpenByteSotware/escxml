import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class DoneData(unittest.TestCase):
 def test_stage118(self):
  with tempfile.TemporaryDirectory() as tmp:
   name='cpp_stage39_donedata'
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/stage118_w3c_donedata.scxml'),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
   g=Path(tmp)/name;exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
