import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).resolve().parent / 'fixtures' / 'explicit_final_cpp17_timer.scxml'

class ExplicitFinalCpp17TimerTest(unittest.TestCase):
    def test_generated_harness(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / 'converter/escxmlc.py'),
                                     str(FIXTURE), '--backend', 'c', '--explicit-final', 'pass',
                                     '-o', tmp], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            outputs = list(Path(tmp).rglob('main.cpp'))
            self.assertEqual(len(outputs), 1)
            text = outputs[0].read_text()
            self.assertIn('std::thread worker', text)
            self.assertIn('ESCX_StateMachineTimerExpired', text)
            self.assertIn('ESCX_StateMachineGetFinalState', text)
            self.assertIn('std::chrono::steady_clock', text)
            cmake = outputs[0].with_name('CMakeLists.txt').read_text()
            self.assertIn('CXX_STANDARD 17', cmake)
            self.assertIn('Threads::Threads', cmake)

if __name__ == '__main__':
    unittest.main()
