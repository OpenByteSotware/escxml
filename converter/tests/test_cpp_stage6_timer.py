import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class TimerHarness(unittest.TestCase):
    def test_delayed_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures/cpp_stage6_delayed_pass_fail.scxml'),'--backend','cpp','-o',tmp,'--name','cpp_stage6_delayed','--explicit-final','pass'],check=True)
            g=Path(tmp)/'cpp_stage6_delayed';exe=Path(tmp)/'timer'
            subprocess.run(['g++','-std=c++17','-pthread','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_stage6_delayed.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True,timeout=7)
if __name__=='__main__': unittest.main()
