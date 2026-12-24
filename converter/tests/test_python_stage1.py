"""Reuse existing C++ Stage 1 SCXML fixtures for the Python backend."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ('cpp_stage1_pass_fail', 'cpp_stage10_assign_pass_fail', 'cpp_stage11_numeric_pass_fail')

class PythonStage1Tests(unittest.TestCase):
    def test_reused_fixtures(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in FIXTURES:
                with self.subTest(name=name):
                    command=[sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(name+'.scxml')),'--backend','python','--output',tmp,'--name',name,'--explicit-final','pass']
                    subprocess.run(command,check=True,cwd=ROOT)
                    result=subprocess.run([sys.executable,str(Path(tmp)/name/'main.py')],cwd=ROOT,check=False)
                    self.assertEqual(result.returncode,0)
    def test_parallel_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage2_parallel_pass_fail.scxml'),'--backend','python','--output',tmp],capture_output=True,text=True,cwd=ROOT)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('parallel',result.stderr)

if __name__=='__main__': unittest.main()
