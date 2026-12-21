"""End-to-end C++ transition-domain regression for W3C 504/505/506/533."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class Stage124CppDomains(unittest.TestCase):
    def test_generated_stage124_reaches_pass(self):
        if not shutil.which('g++'):
            self.skipTest('g++ unavailable')
        name = 'stage124_w3c_transition_domains'
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT/'converter/escxmlc.py'),
                str(ROOT/'converter/tests/fixtures'/ (name+'.scxml')),
                '--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
            g=pathlib.Path(tmp)/name
            exe=pathlib.Path(tmp)/'stage124.exe'
            subprocess.run(['g++','-std=c++17','-pedantic-errors','-I'+str(ROOT/'include'),
                str(ROOT/'src/StateMachine.cpp'),str(g/(name+'.cpp')),
                str(g/'main.cpp'),'-o',str(exe)],check=True)
            result=subprocess.run([str(exe)],timeout=10)
            self.assertEqual(result.returncode,0)
if __name__=='__main__': unittest.main()
