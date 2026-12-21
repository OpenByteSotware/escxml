import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class TargetlessDoneTests(unittest.TestCase):
    def test_generated_cpp_targetless_completion(self):
        fixture = ROOT / 'converter/tests/fixtures/cpp_stage40_targetless_done_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'generated'
            subprocess.run(['python', str(ROOT / 'converter/escxmlc.py'), str(fixture), '--backend', 'cpp', '--output', str(output), '--name', 'cpp_stage40_targetless_done', '--explicit-final', 'pass'], check=True)
            folder = output / 'cpp_stage40_targetless_done'
            exe = Path(tmp) / 'test_done'
            subprocess.run(['g++', '-std=c++17', '-pedantic-errors', '-I'+str(ROOT/'include'), str(ROOT/'src/StateMachine.cpp'), str(folder/'cpp_stage40_targetless_done.cpp'), str(folder/'main.cpp'), '-o', str(exe)], check=True)
            self.assertEqual(subprocess.run([str(exe)]).returncode, 0)

if __name__ == '__main__':
    unittest.main()
