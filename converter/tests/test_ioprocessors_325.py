import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class Ioprocessors325Test(unittest.TestCase):
    def test_ioprocessors_bound_at_startup(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            subprocess.run(['python', str(ROOT/'converter/escxmlc.py'), str(ROOT/'conformance/w3c/mandatory/Auto/test325.scxml'), '--backend', 'c', '-o', str(out), '--name', 'w3c_test325_pass'], check=True)
            g = out/'test325'
            cmd = ['gcc', '-std=c90', '-pedantic-errors', '-I'+str(ROOT/'include'), '-I'+str(g), str(g/'main.c'), str(g/'w3c_test325_pass_machine.c'), *(str(ROOT/'src'/n) for n in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')), '-lm', '-o', str(out/'test325_run')]
            subprocess.run(cmd, check=True)
            subprocess.run([str(out/'test325_run'), '--explicit-final', 'pass'], check=True, timeout=10)
