import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage525ForeachSnapshot(unittest.TestCase):
    def test_implicit_item_and_snapshot(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test525.scxml'),'--backend','c','--output',output,'--name','w3c_test525_pass','--explicit-final','pass'],check=True,cwd=ROOT)
            source=(Path(output)/'test525/w3c_test525_pass_machine.c').read_text()
            self.assertIn('escx_snapshot',source)
            self.assertIn('ESCX_ArrayPush',source)
