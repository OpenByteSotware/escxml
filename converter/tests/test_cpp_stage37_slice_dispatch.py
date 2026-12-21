import subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage37(unittest.TestCase):
 def test_string_slice_and_existing_array_slice(self):
  for filename,name in [('cpp_stage37_string_slice_pass_fail.scxml','stage37'),('cpp_stage19_slicing_copying_pass_fail.scxml','stage19')]:
   with self.subTest(fixture=filename),tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/filename),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
    g=Path(tmp)/name;exe=Path(tmp)/'run'
    subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(g/'main.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
 def test_original_stage107_result(self):
  with tempfile.TemporaryDirectory() as tmp:
   name='stage107_string_ranges'
   subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/stage107_string_ranges.scxml'),'--backend','cpp','--output',tmp,'--name',name],check=True)
   g=Path(tmp)/name
   checker=Path(tmp)/'check.cpp'
   checker.write_text('#include "stage107_string_ranges.hpp"\nint main(){auto m=generated::make_stage107_string_ranges();m.initialize();auto v=m.getValue("result");return v.type==escxml::Value::Type::number && v.number==1111.0?0:1;}\n')
   exe=Path(tmp)/'run'
   subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),'-I'+str(g),str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),str(checker),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
