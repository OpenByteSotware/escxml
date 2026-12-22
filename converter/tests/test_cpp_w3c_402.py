import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class CppW3C402(unittest.TestCase):
    def test_delayed_internal_send_emits_platform_error(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            output = pathlib.Path(tmp) / 'generated'
            name = 'w3c_test402'
            subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'),
                str(ROOT / 'conformance/w3c/official/ecmascript/check401_402_error_event.scxml'),
                '--backend', 'cpp', '--output', str(output), '--name', name,
                '--explicit-final', 'pass'], check=True)
            target = output / name
            source = (target / (name + '.cpp')).read_text()
            self.assertIn('m.raise("error.execution"); return;', source)
            self.assertNotIn('m.raise("probe")', source)
            exe = pathlib.Path(tmp) / 'test402'
            subprocess.run(['g++', '-std=c++17', '-I' + str(ROOT / 'include'),
                '-I' + str(target), str(target / 'main.cpp'),
                str(target / (name + '.cpp')), str(ROOT / 'src/StateMachine.cpp'),
                '-o', str(exe)], check=True)
            self.assertEqual(subprocess.run([str(exe)]).returncode, 0)

if __name__ == '__main__': unittest.main()
