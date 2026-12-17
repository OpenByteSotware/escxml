import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class EventScope319(unittest.TestCase):
    def test_unbound_event_on_initial_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'),
                            str(ROOT / 'conformance/w3c/mandatory/Auto/test319.scxml'),
                            '--backend', 'c', '-o', str(base), '--name', 'w3c_test319_pass',
                            '--explicit-final', 'pass'], check=True, capture_output=True, text=True)
            generated = base / 'test319'
            cfiles = [generated / 'w3c_test319_pass_machine.c',
                      ROOT / 'src/StateMachine.c', ROOT / 'src/StateMachineEventQueue.c',
                      ROOT / 'src/AssertHandler.c']
            objects = []
            for index, source in enumerate(cfiles):
                obj = base / ('unit%d.o' % index)
                subprocess.run(['gcc', '-std=c90', '-pedantic-errors', '-I' + str(ROOT / 'include'),
                                '-I' + str(generated), '-c', str(source), '-o', str(obj)],
                               check=True, capture_output=True, text=True)
                objects.append(str(obj))
            exe = base / 'test319_run'
            subprocess.run(['g++', '-std=c++17', '-I' + str(ROOT / 'include'),
                            '-I' + str(generated), str(generated / 'main.cpp'),
                            *objects, '-lm', '-pthread', '-o', str(exe)],
                           check=True, capture_output=True, text=True)
            result = subprocess.run([str(exe), '--explicit-final', 'pass'],
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
