import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class RegexStage24(unittest.TestCase):
 def test_fixture(self):
  with tempfile.TemporaryDirectory() as tmp:
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage24_regex_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name','cpp_stage24_regex','--explicit-final','pass'],check=True)
   g=Path(tmp)/'cpp_stage24_regex';exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_stage24_regex.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True,timeout=7)
 def test_reject_quantifier(self):
  import importlib.util
  spec=importlib.util.spec_from_file_location('cpp_backend',ROOT/'converter/escxml/backends/cpp.py')
  # Generator rejection is checked through a full fixture to preserve converter semantics.
  text=(ROOT/'converter/tests/fixtures/cpp_stage24_regex_pass_fail.scxml').read_text().replace('/ab/gi','/a+/g')
  with tempfile.TemporaryDirectory() as tmp:
   fixture=Path(tmp)/'invalid.scxml';fixture.write_text(text)
   run=subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(fixture),'--backend','cpp','-o',tmp,'--name','invalid'],capture_output=True,text=True)
   self.assertNotEqual(run.returncode,0)
