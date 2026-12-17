import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class ForeachLiveMutationTest(unittest.TestCase):
    def test_mutated_future_element_is_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT / "converter/escxmlc.py"),
                str(ROOT / "converter/tests/fixtures/foreach/test_10_mutation.scxml"),
                "--backend", "c", "-o", tmp, "--name", "mutation"], check=True)
            source = (pathlib.Path(tmp) / "test_10_mutation" / "mutation_machine.c")
            self.assertTrue(source.exists())
            code = source.read_text()
            self.assertIn("ESCX_ArrayAt(&ctx->arrays[0U],(double)escx_i)", code)
            self.assertNotIn("escx_snapshot", code)

if __name__ == "__main__":
    unittest.main()
