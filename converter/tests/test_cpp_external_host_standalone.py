import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
CASES = [('01_number', 'number_test'), ('02_boolean', 'boolean_test'),
         ('03_string', 'string_test'), ('04_mixed', 'mixed_test'),
         ('05_nested', 'nested_test'), ('06_context', 'context_test'),
         ('stage144_external', 'w3c_test144_external')]

class ExternalHostStandaloneTests(unittest.TestCase):
    def test_generated_executables(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = pathlib.Path(directory) / 'generated'
            for fixture, name in CASES:
                with self.subTest(name=name):
                    subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'),
                                    str(ROOT / 'converter/tests/fixtures' / (fixture + '.scxml')),
                                    '--backend', 'cpp', '--output', str(output), '--name', name,
                                    '--explicit-final', 'pass', '--cpp-external-host',
                                    str(ROOT / 'converter/tests/fixtures/cpp_external_test_host.cpp')], check=True)
                    target = output / name
                    cmake = (target / 'CMakeLists.txt').read_text()
                    self.assertIn('cpp_external_test_host.cpp', cmake)
                    executable = pathlib.Path(directory) / name
                    subprocess.run(['g++', '-std=c++17', '-I' + str(ROOT / 'include'),
                                    '-I' + str(target), str(target / 'main.cpp'),
                                    str(target / (name + '.cpp')),
                                    str(target / 'cpp_external_test_host.cpp'),
                                    str(ROOT / 'src/StateMachine.cpp'), '-o', str(executable)], check=True)
                    self.assertEqual(subprocess.run([str(executable)], check=False).returncode, 0)

if __name__ == '__main__':
    unittest.main()
