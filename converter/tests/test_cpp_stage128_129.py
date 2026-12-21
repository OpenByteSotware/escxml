"""End-to-end C++ local invocation regression. Run from repository root."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class InvokeCppTests(unittest.TestCase):
    def test_local_invoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'generated'
            for number in (128, 129):
                name = f'stage{number}_parent'
                child = f'stage{number}_child'
                subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                    str(ROOT/'converter/tests/fixtures'/f'{name}.scxml'),
                    '--backend','cpp','--output',str(out),'--name',name,
                    '--explicit-final','pass'],check=True)
                source = out/name
                harness = source/'main.cpp'
                if number == 129:
                    harness = Path(tmp)/'ping.cpp'
                    harness.write_text('#include "stage129_parent.hpp"\nint main(){auto m=generated::make_stage129_parent();'
                        'if(m.initialize()!=escxml::Status::processed)return 2;'
                        'if(m.dispatch("ping")!=escxml::Status::processed)return 3;'
                        'return m.isFinished()&&m.finalState()=="pass"?0:1;}\n')
                exe = Path(tmp)/name
                subprocess.run(['g++','-std=c++17','-I'+str(ROOT/'include'),'-I'+str(source),
                    str(ROOT/'src/StateMachine.cpp'),str(harness),str(source/f'{name}.cpp'),
                    str(out/child/f'{child}.cpp'),'-o',str(exe)],check=True)
                subprocess.run([str(exe)],check=True)

if __name__=='__main__': unittest.main()
