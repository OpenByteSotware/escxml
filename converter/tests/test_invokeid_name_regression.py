"""W3C Test228: child completion exposes the declared invocation ID."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class InvokeIdRegression(unittest.TestCase):
    def test_w3c_228_generated_invokeid(self):
        root = Path(__file__).resolve().parents[2]
        fixture = Path(__file__).parent / 'fixtures' / 'invokeid_name_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            command = [sys.executable, str(root / 'converter' / 'escxmlc.py'), str(fixture), '--backend', 'c', '-o', tmp, '--name', 'invokeid_name_pass_fail', '--explicit-final', 'pass']
            subprocess.run(command, check=True)
            generated = (Path(tmp) / fixture.stem / 'invokeid_name_pass_fail_machine.c').read_text()
            self.assertIn('if(e->invoke_id==0U)return', generated)
            self.assertIn('current_event_invokeid', generated)


if __name__ == '__main__':
    unittest.main()
