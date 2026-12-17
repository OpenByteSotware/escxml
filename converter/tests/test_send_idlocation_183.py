import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class SendIdLocationTest(unittest.TestCase):
    def test_183(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            name='w3c_test183_pass'
            subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'conformance/w3c/mandatory/Auto/test183.scxml'),'--backend','c','-o',str(out),'--name',name],check=True)
            gen=out/'test183'
            exe=out/name
            subprocess.run(['gcc','-std=c90','-pedantic-errors','-w','-I'+str(ROOT/'include'),'-I'+str(gen),str(gen/'main.c'),str(gen/(name+'_machine.c')),str(ROOT/'src/StateMachine.c'),str(ROOT/'src/StateMachineEventQueue.c'),str(ROOT/'src/AssertHandler.c'),'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe),'--explicit-final','pass'],check=True,timeout=10)
if __name__=='__main__':unittest.main()
