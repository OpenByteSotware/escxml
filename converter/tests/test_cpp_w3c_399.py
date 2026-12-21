import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class W3C399(unittest.TestCase):
    def test_original_mandatory(self):
        with tempfile.TemporaryDirectory() as tmp:
            args=[sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test399.scxml'),'--backend','cpp','-o',tmp,'--name','w3c_test399_cpp','--explicit-final','pass']
            subprocess.run(args,check=True)
            g=Path(tmp)/'w3c_test399_cpp';exe=Path(tmp)/'test399'
            subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'w3c_test399_cpp.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True,timeout=10)
if __name__=='__main__': unittest.main()
