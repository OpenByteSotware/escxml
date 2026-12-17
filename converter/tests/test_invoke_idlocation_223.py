"""Regression for W3C mandatory Test223 invoke idlocation."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class InvokeIdLocation223(unittest.TestCase):
    def test_generated_invoke_idlocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            subprocess.run(['python', str(ROOT/'converter/escxmlc.py'), str(ROOT/'conformance/w3c/mandatory/Auto/test223.scxml'), '--backend','c','-o',str(out),'--name','w3c_test223_pass'],check=True)
            parent = out/'test223'
            child = next(p for p in out.iterdir() if p.name.startswith('ix_'))
            source = (parent/'w3c_test223_pass_machine.c').read_text()
            self.assertIn('c->values[0U]=',source)
            exe=out/'test223_run'
            subprocess.run(['gcc','-std=c90','-pedantic-errors','-I'+str(ROOT/'include'),'-I'+str(parent),str(parent/'main.c'),str(parent/'w3c_test223_pass_machine.c'),str(next(child.glob('*_machine.c'))),str(ROOT/'src/StateMachine.c'),str(ROOT/'src/StateMachineEventQueue.c'),str(ROOT/'src/AssertHandler.c'),'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe),'--explicit-final','pass'],check=True,timeout=10)
