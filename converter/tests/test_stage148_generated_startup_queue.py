"""Generated standalone harness must drain startup self-send events before verdict."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class GeneratedStartupQueueTests(unittest.TestCase):
    def test_423_invoked_child_and_startup_external_event(self):
        import shutil
        if shutil.which("gcc") is None:
            self.skipTest("gcc unavailable")
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "generated"
            fixture = ROOT / "converter/tests/fixtures/stage148_test423_parent.scxml"
            cmd = [sys.executable, str(ROOT / "converter/escxmlc.py"), str(fixture),
                   "--backend", "c", "--explicit-final", "pass", "-o", str(out)]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            parent = out / "stage148_test423_parent"
            child = out / "stage148_test423_child"
            sources = [parent / "main.c", parent / "stage148_test423_parent_machine.c",
                       child / "stage148_test423_child_machine.c"]
            sources.extend(ROOT / "src" / name for name in
                           ("StateMachine.c", "StateMachineEventQueue.c", "AssertHandler.c"))
            exe = Path(temp) / "test423"
            subprocess.run(["gcc", "-std=c90", "-I" + str(ROOT / "include"),
                            "-I" + str(parent), "-I" + str(child),
                            *map(str, sources), "-lm", "-o", str(exe)],
                           check=True, capture_output=True, text=True)
            result = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)


if __name__ == "__main__":
    unittest.main()
