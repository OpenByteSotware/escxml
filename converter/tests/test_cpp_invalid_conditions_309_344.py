"""Focused C++17 generated-runtime regression for invalid condition error events."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class InvalidConditionCppTests(unittest.TestCase):
    def test_309_344(self):
        compiler = shutil.which('g++') or shutil.which('clang++')
        if not compiler:
            self.skipTest('C++17 compiler unavailable')
        with tempfile.TemporaryDirectory() as temp:
            for number, suffix in ((309, 'bad_condition'), (344, 'error_condition')):
                with self.subTest(number=number):
                    name = 'w3c_test%d' % number
                    source = ROOT / 'conformance/w3c/official/ecmascript' / ('b%d_%s.scxml' % (number, suffix))
                    subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'), str(source), '--backend', 'cpp', '--output', temp, '--name', name, '--explicit-final', 'pass'], check=True)
                    generated = pathlib.Path(temp) / name
                    executable = generated / 'run'
                    subprocess.run([compiler, '-std=c++17', '-I' + str(ROOT / 'include'), str(ROOT / 'src/StateMachine.cpp'), str(generated / (name + '.cpp')), str(generated / 'main.cpp'), '-o', str(executable)], check=True)
                    self.assertEqual(subprocess.run([str(executable)], check=False).returncode, 0)

if __name__ == '__main__':
    unittest.main()
