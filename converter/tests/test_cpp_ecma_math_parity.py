"""C++ Math conversion and standalone execution parity fixtures."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
FIXTURES=('stage_ecma_numeric_math_time','numeric_round_edges','stage_numeric_sign_pass_fail','stage_numeric_cbrt_pass_fail','math_constants_pass_fail','stage3_math_functions_pass_fail','stage4_numeric_extensions','stage5_hyperbolic_pass_fail','stage6_inverse_hyperbolic_pass_fail','math_loge_pass_fail')
class CppEcmaMathParity(unittest.TestCase):
    def test_fixtures(self):
        cc=shutil.which('g++') or shutil.which('clang++')
        if not cc:self.skipTest('C++17 compiler unavailable')
        with tempfile.TemporaryDirectory() as tmp:
            for name in FIXTURES:
                with self.subTest(name=name):
                    subprocess.run([sys.executable,str(ROOT/'converter/escxmlc.py'),str(ROOT/'converter/tests/fixtures'/(name+'.scxml')),'--backend','cpp','--output',tmp,'--name',name,'--explicit-final','pass'],check=True)
                    gen=pathlib.Path(tmp)/name
                    exe=gen/'run'
                    subprocess.run([cc,'-std=c++17','-I'+str(ROOT/'include'),str(ROOT/'src/StateMachine.cpp'),str(gen/(name+'.cpp')),str(gen/'main.cpp'),'-o',str(exe)],check=True)
                    self.assertEqual(subprocess.run([str(exe)],check=False).returncode,0)
if __name__=='__main__':unittest.main()
