import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage36(unittest.TestCase):
 def test_generation_and_compilation(self):
  with tempfile.TemporaryDirectory() as tmp:
   for fixture,name in [('stage106_string_methods.scxml','stage106'),('stage110_regex_replace.scxml','stage110'),('cpp_stage36_string_assign_pass_fail.scxml','stage36')]:
    with self.subTest(fixture=fixture):
     subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/fixture),'--backend','cpp','--output',tmp,'--name',name]+(['--explicit-final','pass'] if name=='stage36' else []),check=True)
     g=Path(tmp)/name;exe=Path(tmp)/(name+'_run')
     subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
     if name=='stage36': subprocess.run([str(exe)],check=True)
