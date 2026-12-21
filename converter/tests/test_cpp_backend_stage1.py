import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / 'converter/tests/fixtures/cpp_stage1_pass_fail.scxml'

class CppBackendStage1(unittest.TestCase):
    def test_generate_and_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'), str(FIXTURE),
                            '--backend', 'cpp', '-o', tmp, '--name', 'cpp_stage1',
                            '--explicit-final', 'pass'], check=True)
            generated = Path(tmp)/'cpp_stage1'
            for filename in ('cpp_stage1.hpp','cpp_stage1.cpp','main.cpp','CMakeLists.txt'):
                self.assertTrue((generated/filename).exists())
            executable = Path(tmp)/'cpp_stage1_test'
            subprocess.run(['g++','-std=c++17','-pedantic-errors', '-I'+str(ROOT/'include'),
                            str(ROOT/'src/StateMachine.cpp'),str(generated/'cpp_stage1.cpp'),
                            str(generated/'main.cpp'),'-o',str(executable)],check=True)
            subprocess.run([str(executable)],check=True)

if __name__ == '__main__': unittest.main()
