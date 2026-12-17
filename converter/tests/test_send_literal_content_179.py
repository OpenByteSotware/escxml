import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class SendLiteralContent179(unittest.TestCase):
    def test_literal_content_reaches_event_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            subprocess.run(['python', str(ROOT/'converter/escxmlc.py'), str(ROOT/'conformance/w3c/mandatory/Auto/test179.scxml'), '--backend','c','-o',str(out),'--name','w3c_test179_pass'], check=True)
            gen=out/'test179'
            exe=out/'test179_bin'
            subprocess.run(['gcc','-std=c90','-pedantic-errors','-I'+str(ROOT/'include'),'-I'+str(gen),str(gen/'main.c'),str(gen/'w3c_test179_pass_machine.c'),str(ROOT/'src/StateMachine.c'),str(ROOT/'src/StateMachineEventQueue.c'),str(ROOT/'src/AssertHandler.c'),'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe),'--explicit-final','pass'],check=True,timeout=10)
