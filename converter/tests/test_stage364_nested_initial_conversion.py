import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class NestedInitialConversion(unittest.TestCase):
    def test_364_generates_without_stop_iteration(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test364.scxml'),'--backend','c','--output',output,'--name','w3c_test364_pass','--explicit-final','pass'],cwd=ROOT,check=True)
            self.assertTrue((Path(output)/'test364/w3c_test364_pass_machine.c').is_file())
