"""Stage 150: verify generated invoke regressions and fail-closed verdicts."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = (
    ("stage149_test422_parent", "stage149_test422_child"),
    ("stage148_test423_parent", "stage148_test423_child"),
)


class InvokeVerdictRegression(unittest.TestCase):
    def test_generated_c90_invoke_and_explicit_verdict(self):
        compilers = [c for c in ("gcc", "clang") if shutil.which(c)]
        if not compilers:
            self.skipTest("C90 compiler unavailable")
        for parent_name, child_name in CASES:
            for compiler in compilers:
                for expected_final, expected_success in (("pass", True), ("fail", False)):
                    with self.subTest(parent=parent_name, compiler=compiler, expected=expected_final):
                        with tempfile.TemporaryDirectory() as temp:
                            out = Path(temp) / "generated"
                            fixture = ROOT / "converter/tests/fixtures" / (parent_name + ".scxml")
                            result = subprocess.run([
                                sys.executable, str(ROOT / "converter/escxmlc.py"),
                                str(fixture), "--backend", "c", "--explicit-final",
                                expected_final, "-o", str(out),
                            ], capture_output=True, text=True)
                            self.assertEqual(result.returncode, 0, result.stderr)
                            parent = out / parent_name
                            child = out / child_name
                            sources = [parent / "main.c", parent / (parent_name + "_machine.c"),
                                       child / (child_name + "_machine.c")]
                            sources.extend(ROOT / "src" / name for name in (
                                "StateMachine.c", "StateMachineEventQueue.c", "AssertHandler.c"))
                            exe = Path(temp) / "machine"
                            built = subprocess.run([
                                compiler, "-std=c90", "-I" + str(ROOT / "include"),
                                "-I" + str(parent), "-I" + str(child),
                                *map(str, sources), "-lm", "-o", str(exe),
                            ], capture_output=True, text=True)
                            self.assertEqual(built.returncode, 0, built.stderr)
                            run = subprocess.run([str(exe)], capture_output=True, text=True, timeout=10)
                            self.assertEqual(run.returncode == 0, expected_success,
                                             run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
