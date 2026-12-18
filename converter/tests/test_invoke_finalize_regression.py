"""Regression: invoke finalize sees child event data before transition selection."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class InvokeFinalizeRegression(unittest.TestCase):
    def test_generated_finalize_callback(self):
        root=Path(__file__).resolve().parents[2]
        fixture=Path(__file__).parent/'fixtures'/'invoke_finalize_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(root/'converter'/'escxmlc.py'),str(fixture),'--backend','c','-o',output,'--name','invoke_finalize_pass_fail','--explicit-final','pass'],check=True)
            source=(Path(output)/fixture.stem/'invoke_finalize_pass_fail_machine.c').read_text()
            self.assertIn('invoke_finalize_0',source)
            self.assertIn('ESCX_ValueObjectGet(*(const ESCX_Value*)e->data',source)
            self.assertIn('invoke_finalize_0,invoke_finalize_pass_fail_invoke_initialize_0',source)

if __name__=='__main__': unittest.main()
