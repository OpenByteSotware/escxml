"""Stage 142: internal event ordering after eventless stabilization."""
import csv
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class Stage142Tests(unittest.TestCase):
    def test_assertion_421_native(self):
        result = subprocess.run([str(ROOT / "conformance/bin/test421")], timeout=10,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(0, result.returncode, result.stderr.decode(errors="replace"))

    def test_manifest_and_fixture(self):
        with (ROOT / "conformance/W3C_IRP_MANIFEST.csv").open(newline="") as f:
            rows = {row["assertion_id"]: row for row in csv.DictReader(f)}
        self.assertEqual("PASS-ADAPTED", rows["421"]["disposition"])
        fixture = (ROOT / "conformance/w3c/official/ecmascript/test421.scxml").read_text()
        self.assertIn('target="pass"', fixture)
        self.assertIn('target="fail"', fixture)
        self.assertIn('<raise event="go"', fixture)

if __name__ == "__main__":
    unittest.main()
