import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class ProcessorLocationTests(unittest.TestCase):
    def test_location_and_targetexpr(self):
        with tempfile.TemporaryDirectory() as output:
            for n in (500,501):
                subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/f'conformance/w3c/mandatory/Auto/test{n}.scxml'),'--backend','c','--output',output,'--name',f'w3c_test{n}_pass','--explicit-final','pass'],check=True,cwd=ROOT)
                source=(Path(output)/f'test{n}'/f'w3c_test{n}_pass_machine.c').read_text()
                self.assertIn('ESCX_SEND_TARGET_SELF' if n==501 else 'ESCX_ValueStringCopyUtf8',source)
