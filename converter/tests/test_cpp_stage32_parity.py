"""Stage 32 cross-backend smoke test. No production sources are changed."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / 'converter/tests/fixtures/cpp_stage32_parity_pass_fail.scxml'

class Stage32Parity(unittest.TestCase):
    def test_common_numeric_final_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for backend in ('c', 'cpp'):
                output = base / backend
                subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'),
                                str(FIXTURE), '--backend', backend, '-o', str(output),
                                '--name', 'cpp_stage32_parity', '--explicit-final', 'pass'], check=True)
                generated = output / (FIXTURE.stem if backend == 'c' else 'cpp_stage32_parity')
                self.assertTrue((generated / 'CMakeLists.txt').is_file())
                if backend == 'cpp':
                    executable = base / 'cpp_run'
                    subprocess.run(['g++', '-std=c++17', '-pedantic-errors',
                                    '-I' + str(ROOT / 'include'), str(ROOT / 'src/StateMachine.cpp'),
                                    str(generated / 'cpp_stage32_parity.cpp'),
                                    str(generated / 'main.cpp'), '-o', str(executable)], check=True)
                    subprocess.run([str(executable)], check=True, timeout=10)
                elif shutil.which('cmake'):
                    build = base / 'c_build'
                    subprocess.run(['cmake', '-S', str(output), '-B', str(build),
                                    '-DESCXML_RUNTIME_DIR=' + str(ROOT)], check=True, capture_output=True)
                    subprocess.run(['cmake', '--build', str(build)], check=True, capture_output=True)
                    candidates = list(build.rglob('cpp_stage32_parity')) + list(build.rglob('cpp_stage32_parity.exe'))
                    self.assertTrue(candidates, 'C backend executable missing')
                    subprocess.run([str(candidates[0])], check=True, timeout=10)
                else:
                    # The C generation is still asserted; runtime execution requires CMake.
                    self.assertTrue((generated / 'cpp_stage32_parity_machine.c').is_file())
