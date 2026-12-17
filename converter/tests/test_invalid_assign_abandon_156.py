import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

class InvalidAssignmentAbandon(unittest.TestCase):
    def test_foreach_abandons_after_execution_error(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                            str(ROOT/'conformance/w3c/mandatory/Auto/test156.scxml'),
                            '--backend', 'c', '--output', output,
                            '--name', 'w3c_test156_pass', '--explicit-final', 'pass'],
                           check=True, cwd=ROOT)
            source = (Path(output)/'test156/w3c_test156_pass_machine.c').read_text()
            self.assertRegex(source, r'ESCX_StateMachineRaiseInternal\(m,\(ESCX_BYTE_T\)\d+U,\(void\*\)0\);')
            self.assertRegex(source, r'if\(r!=\(int\)ESCX_STATUS_PROCESSED\)return r;\s+return \(int\)ESCX_STATUS_PROCESSED;')
