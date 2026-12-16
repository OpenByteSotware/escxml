import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class SelfTargets(unittest.TestCase):
    def test_bounded_self_origin_targets(self):
        with tempfile.TemporaryDirectory() as output:
            for n in (336,349,350):
                subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/f'conformance/w3c/mandatory/Auto/test{n}.scxml'),'--backend','c','--output',output,'--name',f'w3c_test{n}_pass','--explicit-final','pass'],cwd=ROOT,check=True)
                source=(Path(output)/f'test{n}'/f'w3c_test{n}_pass_machine.c').read_text()
                self.assertIn('ESCX_SEND_TARGET_SELF',source)
