"""Regression for worker-owned explicit-final harness generation."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).resolve().parent / 'fixtures' / 'worker_harness_pass_fail.scxml'


class WorkerOwnedHarnessVerification(unittest.TestCase):
    def test_worker_owns_engine_and_timer_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / 'converter' / 'escxmlc.py'),
                                     str(FIXTURE), '--backend', 'c',
                                     '--explicit-final', 'pass', '-o', tmp],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            mains = list(Path(tmp).rglob('main.cpp'))
            self.assertEqual(len(mains), 1)
            source = mains[0].read_text()
            self.assertIn('static int ESCX_HarnessRun(ESCX_HarnessClock& clock)', source)
            self.assertIn('std::thread worker', source)
            worker_body = source.split('static int ESCX_HarnessRun(', 1)[1].split('\nint main(void)', 1)[0]
            main_body = source.split('\nint main(void)', 1)[1]
            for operation in ('worker_harness_pass_fail_initialize(', 'ESCX_StateMachineStart(',
                              'ESCX_StateMachineTimerExpired(', 'ESCX_StateMachineGetFinalState('):
                self.assertIn(operation, worker_body)
                self.assertNotIn(operation, main_body)
            self.assertIn('worker.join()', main_body)
            self.assertIn('clock.changed.wait(', main_body)
            self.assertIn('ESCX_HarnessCancel', source)
            self.assertIn('std::chrono::steady_clock', source)
            self.assertIn('CXX_STANDARD 17', mains[0].with_name('CMakeLists.txt').read_text())


if __name__ == '__main__':
    unittest.main()
