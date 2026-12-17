import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

class InvalidForeachRuntime(unittest.TestCase):
    def test_w3c_152_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                str(ROOT/'conformance/w3c/mandatory/Auto/test152.scxml'),
                '--backend','c','-o',str(base),'--name','w3c_test152_pass',
                '--explicit-final','pass'],check=True)
            generated = base/'test152'
            cfiles = [generated/'w3c_test152_pass_machine.c',ROOT/'src/StateMachine.c',
                      ROOT/'src/StateMachineEventQueue.c',ROOT/'src/AssertHandler.c']
            objects=[]
            for index,src in enumerate(cfiles):
                obj=base/('unit%d.o'%index)
                subprocess.run(['gcc','-std=c90','-pedantic-errors','-I'+str(ROOT/'include'),
                    '-I'+str(generated),'-c',str(src),'-o',str(obj)],check=True)
                objects.append(str(obj))
            exe=base/'test152_run'
            subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),'-I'+str(generated),
                str(generated/'main.cpp'),*objects,'-lm','-pthread','-o',str(exe)],check=True)
            result=subprocess.run([str(exe)],capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
