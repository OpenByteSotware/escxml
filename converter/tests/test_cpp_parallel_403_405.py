"""Regression for conflict-free parallel transition selection in the C++ runtime."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]


class ParallelTransitionConformance(unittest.TestCase):
    def test_w3c_403_405(self):
        if shutil.which('g++') is None:
            self.skipTest('g++ unavailable')
        for number in (403, 405):
            with self.subTest(w3c=number), tempfile.TemporaryDirectory() as tmp:
                name = 'w3c_test' + str(number)
                source = ROOT / 'conformance/w3c/adapted/ecmascript' / ('test' + str(number) + '.scxml')
                generated = pathlib.Path(tmp) / name
                subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'), str(source),
                                '--backend', 'cpp', '--output', tmp, '--name', name,
                                '--explicit-final', 'pass'], check=True, capture_output=True, text=True)
                exe = pathlib.Path(tmp) / (name + '.exe')
                subprocess.run(['g++', '-std=c++17', '-pedantic-errors', '-I' + str(ROOT / 'include'),
                                str(ROOT / 'src/StateMachine.cpp'), str(generated / (name + '.cpp')),
                                str(generated / 'main.cpp'), '-o', str(exe)],
                               check=True, capture_output=True, text=True)
                result = subprocess.run([str(exe)], capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
