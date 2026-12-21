import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CLI=ROOT/'converter/escxmlc.py'
FIX=ROOT/'converter/tests/fixtures/cpp_stage1_pass_fail.scxml'
class GeneratedCMake(unittest.TestCase):
    def test_cpp_recreates_root_and_mixed_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'generated'
            for backend,name in [('cpp','cpp_stage1'),('c','c_stage1'),('cpp','cpp_stage1b')]:
                subprocess.run([sys.executable,str(CLI),str(FIX),'--backend',backend,'-o',str(out),'--name',name,'--explicit-final','pass'],check=True)
                root=(out/'CMakeLists.txt').read_text()
                self.assertIn('add_subdirectory',root)
                self.assertTrue((out/(name if backend == 'cpp' else FIX.stem)/'CMakeLists.txt').exists())
            self.assertIn('LANGUAGES CXX',(out/'cpp_stage1/CMakeLists.txt').read_text())
            self.assertIn('escxml_cpp_runtime',(out/'cpp_stage1b/CMakeLists.txt').read_text())
if __name__=='__main__': unittest.main()
