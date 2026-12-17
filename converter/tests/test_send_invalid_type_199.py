import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class InvalidSendTypeTest(unittest.TestCase):
    def test_invalid_processor_raises_error_and_abandons_send(self):
        source = ROOT / 'conformance/w3c/mandatory/Auto/test199.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'), str(source), '-o', tmp, '--backend', 'c', '--name', 'w3c_test199_pass', '--explicit-final', 'pass'], check=True)
            generated = next(Path(tmp).rglob('*_machine.c')).read_text()
            self.assertIn('ESCX_StateMachineRaiseInternal(m,', generated)
            self.assertIn('return (int)ESCX_STATUS_PROCESSED;', generated)

if __name__ == '__main__':
    unittest.main()
