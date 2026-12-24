"""Compile existing SCXML fixtures and execute bytecode-only artifacts."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

class BytecodeTests(unittest.TestCase):
    def test_bytecode_without_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            for fixture in ('cpp_stage1_pass_fail','cpp_stage10_assign_pass_fail','cpp_stage11_numeric_pass_fail'):
                with self.subTest(fixture=fixture):
                    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(fixture+'.scxml')),'--backend','python','--output',tmp,'--name',fixture,'--explicit-final','pass'],check=True)
                    subprocess.run([sys.executable,str(ROOT/'converter/build_python.py'),'--output',tmp,'--name',fixture],check=True)
                    folder=Path(tmp)/fixture
                    (folder/'main.py').unlink()
                    (folder/'state_machine.py').unlink()
                    result=subprocess.run([sys.executable,str(folder/'main.pyc')],check=False)
                    self.assertEqual(result.returncode,0)

if __name__=='__main__': unittest.main()
