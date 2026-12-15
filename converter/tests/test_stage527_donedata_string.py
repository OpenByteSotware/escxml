import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class Stage527DoneDataString(unittest.TestCase):
    def test_generated_string_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                str(ROOT/'conformance/w3c/mandatory/Auto/test527.scxml'),
                '--backend','c','--output',tmp,'--name','w3c_test527_pass',
                '--explicit-final','pass'],cwd=ROOT,check=True)
            source=(pathlib.Path(tmp)/'test527/w3c_test527_pass_machine.c').read_text()
            self.assertIn('done_data_string',source)
            self.assertIn('ESCX_ValueStringCopyUtf8',source)
