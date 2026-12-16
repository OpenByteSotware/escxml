import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InvalidDataConversion(unittest.TestCase):
    def test_277_generates_undefined_storage(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test277.scxml'),'--backend','c','--output',output,'--name','w3c_test277_pass','--explicit-final','pass'],cwd=ROOT,check=True)
            source=(Path(output)/'test277/w3c_test277_pass_machine.c').read_text()
            self.assertIn('ESCX_ValueUndefined()',source)
