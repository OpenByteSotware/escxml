import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ReadonlyAssignments(unittest.TestCase):
    def test_readonly_assignments_lower_to_error_event(self):
        with tempfile.TemporaryDirectory() as output:
            for n in (322,324,326,346):
                subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/f'conformance/w3c/mandatory/Auto/test{n}.scxml'),'--backend','c','--output',output,'--name',f'w3c_test{n}_pass','--explicit-final','pass'],cwd=ROOT,check=True)
                source=(Path(output)/f'test{n}'/f'w3c_test{n}_pass_machine.c').read_text()
                self.assertIn('ESCX_StateMachineRaiseInternal',source)
