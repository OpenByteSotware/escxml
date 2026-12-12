import subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIXTURE=Path(__file__).parent/'fixtures/worker_harness_pass_fail.scxml'
class WorkerHarnessTest(unittest.TestCase):
 def test_explicit_final(self):
  with tempfile.TemporaryDirectory() as d:
   subprocess.run([sys.executable,str(ROOT/'escxmlc.py'),str(FIXTURE),'-o',d,'--backend','c','--explicit-final','pass'],check=True)
   text=(Path(d)/'worker_harness_pass_fail/main.cpp').read_text()
   for phrase in ('ESCX_HarnessRun','std::thread worker','clock.changed.wait(lock','ESCX_StateMachineTimerExpired'):
    self.assertIn(phrase,text)
 def test_plain_c(self):
  with tempfile.TemporaryDirectory() as d:
   subprocess.run([sys.executable,str(ROOT/'escxmlc.py'),str(FIXTURE),'-o',d,'--backend','c'],check=True)
   self.assertTrue((Path(d)/'worker_harness_pass_fail/main.c').exists())
   self.assertFalse((Path(d)/'worker_harness_pass_fail/main.cpp').exists())
