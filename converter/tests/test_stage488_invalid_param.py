import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InvalidDoneParam(unittest.TestCase):
    def test_488_converts_and_emits_absent_payload(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test488.scxml'),'--backend','c','--output',output,'--name','w3c_test488_pass','--explicit-final','pass'],cwd=ROOT,check=True)
            source=(Path(output)/'test488/w3c_test488_pass_machine.c').read_text()
            self.assertIn('ESCX_STATUS_CALLBACK_FAILED',source)
            self.assertIn('*payload=(void*)0',source)
