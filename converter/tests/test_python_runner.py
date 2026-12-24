"""Regression for Windows phantom paths and incompatible .pyc magic."""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'converter'))
from run_python_tests import run_suite

class RunnerTests(unittest.TestCase):
    def test_real_files_and_stale_bytecode(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            name='py_stage1'
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage1_pass_fail.scxml'),'--backend','python','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
            subprocess.run([sys.executable,str(ROOT/'converter/build_python.py'),'--output',tmp,'--name',name],check=True)
            path=out/name/'main.pyc'
            data=path.read_bytes()
            path.write_bytes(b'BAD!'+data[4:])
            self.assertEqual(run_suite(out),0)
            self.assertEqual(path.read_bytes()[:4],importlib.util.MAGIC_NUMBER)
            (out/name/'main.py').unlink()
            (out/name/'state_machine.py').unlink()
            self.assertEqual(run_suite(out),0)
            path.write_bytes(b'BAD!'+path.read_bytes()[4:])
            self.assertEqual(run_suite(out),1)
            self.assertEqual(run_suite(out/'missing'),2)

if __name__=='__main__': unittest.main()
