import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
class CppW3C396(unittest.TestCase):
    def test_mandatory_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'), str(ROOT/'conformance/w3c/mandatory/Auto/test396.scxml'), '--backend','cpp','-o',tmp,'--name','cpp_w3c_test396','--explicit-final','pass'],check=True)
            g=Path(tmp)/'cpp_w3c_test396'
            exe=Path(tmp)/'w3c396'
            subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(g/'cpp_w3c_test396.cpp'),str(g/'main.cpp'),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
