import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class TestStage529LiteralDoneData(unittest.TestCase):
    def test_literal_donedata_converts(self):
        with tempfile.TemporaryDirectory() as tmp:
            command = [sys.executable, str(ROOT / "converter/escxmlc.py"),
                       str(ROOT / "conformance/w3c/mandatory/Auto/test529.scxml"),
                       "--backend", "c", "--output", tmp,
                       "--name", "w3c_test529_pass", "--explicit-final", "pass"]
            subprocess.run(command, check=True, cwd=ROOT)
            generated = Path(tmp) / "test529" / "w3c_test529_pass_machine.c"
            source = generated.read_text(encoding="ascii")
            self.assertIn("done_data_literal=ESCX_ValueNumber(21.0)", source)
            self.assertIn("&ctx->done_data_literal", source)
