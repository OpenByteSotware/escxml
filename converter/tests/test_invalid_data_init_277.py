import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class InvalidDataInitializer277(unittest.TestCase):
    def test_error_precedes_onentry_raise(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['python', str(ROOT/'converter/escxmlc.py'), str(ROOT/'conformance/w3c/mandatory/Auto/test277.scxml'), '--backend', 'c', '-o', tmp, '--name', 'w3c_test277_pass'], check=True)
            source = (pathlib.Path(tmp)/'test277'/'w3c_test277_pass_machine.c').read_text()
            entry = source.split('static int w3c_test277_pass_state_entry_0(')[1].split('static int w3c_test277_pass_state_entry_1(')[0]
            self.assertLess(entry.index('(ESCX_BYTE_T)2U'), entry.index('(ESCX_BYTE_T)3U'))

if __name__ == '__main__': unittest.main()
