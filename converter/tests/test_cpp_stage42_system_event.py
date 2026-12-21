import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage42(unittest.TestCase):
 def test_system_event(self):
  for stage in (120,121,122):
   with self.subTest(stage=stage),tempfile.TemporaryDirectory() as tmp:
    fixture=next((ROOT/'converter/tests/fixtures').glob('stage%d_w3c_*.scxml'%stage));name='stage%d'%stage
    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(fixture),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
    g=Path(tmp)/name;exe=Path(tmp)/'run'
    subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
