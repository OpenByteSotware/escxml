import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ExternalDelivery(unittest.TestCase):
 def test_startup_external_send(self):
  with tempfile.TemporaryDirectory() as tmp:
   name='cpp_stage34_external_delivery'
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage34_external_delivery_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name',name,'--explicit-final','pass'],check=True)
   g=Path(tmp)/name;exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True,timeout=10)
