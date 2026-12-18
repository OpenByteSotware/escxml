"""Mandatory test245: undeclared child datamodel name is not bound by invoke namelist."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class UnboundInvokeGuard(unittest.TestCase):
    def test_245_unbound_guard_does_not_require_callback(self):
        root=Path(__file__).resolve().parents[2]
        fixture=Path(__file__).parent/'fixtures'/'invoke_unbound_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(root/'converter'/'escxmlc.py'),str(fixture),'--backend','c','-o',output,'--name','invoke_unbound_pass_fail','--explicit-final','pass'],check=True)
            child_files=list(Path(output).glob('ix_*/*_machine.c'))
            self.assertEqual(len(child_files),1)
            self.assertIn('unbound datamodel name: condition disabled',child_files[0].read_text())

if __name__=='__main__': unittest.main()
