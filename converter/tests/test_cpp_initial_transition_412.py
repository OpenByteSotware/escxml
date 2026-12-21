"""W3C adapted 412: parent entry, initial transition, child entry ordering."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class InitialTransition412(unittest.TestCase):
    def test_initial_action_order(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'generated'; name='w3c_adapt_test412'
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/adapted/ecmascript/test412.scxml'),'--backend','cpp','--output',str(out),'--name',name,'--explicit-final','pass'],check=True)
            g=out/name; exe=Path(td)/name
            subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),'-I'+str(g),str(ROOT/'src/StateMachine.cpp'),str(g/'main.cpp'),str(g/(name+'.cpp')),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
