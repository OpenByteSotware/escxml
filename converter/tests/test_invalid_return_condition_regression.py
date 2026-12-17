import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class InvalidReturnConditionRegression(unittest.TestCase):
    def test_w3c_309_344_explicit_final(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            for number in (309, 344):
                name = 'w3c_test%d_pass' % number
                src = ROOT / 'conformance/w3c/mandatory/Auto' / ('test%d.scxml' % number)
                subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'), str(src), '--backend', 'c', '-o', str(out), '--name', name], check=True)
                gen = out / ('test%d' % number)
                exe = out / name
                subprocess.run(['gcc', '-std=c90', '-pedantic-errors', '-w', '-I'+str(ROOT/'include'), '-I'+str(gen), str(gen/'main.c'), str(gen/(name+'_machine.c')), str(ROOT/'src/StateMachine.c'), str(ROOT/'src/StateMachineEventQueue.c'), str(ROOT/'src/AssertHandler.c'), '-lm', '-o', str(exe)], check=True)
                subprocess.run([str(exe), '--explicit-final', 'pass'], check=True, timeout=10)

if __name__ == '__main__':
    unittest.main()
