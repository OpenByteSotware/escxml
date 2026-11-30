import json, tempfile, unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from escxml import DiagnosticError, parse_file
from escxml.backends.registry import get, names

class Stage81ParserTests(unittest.TestCase):
    def test_structural_ir_is_deterministic_and_language_neutral(self):
        path = ROOT / "tests/fixtures/structural.scxml"
        first = parse_file(path).to_dict()
        second = parse_file(path).to_dict()
        self.assertEqual(first, second)
        self.assertEqual("escxml.scxml-ir", first["schema"])
        self.assertEqual(["root"], first["initial"])
        self.assertEqual("parallel", first["states"][0]["states"][1]["kind"])
        transition = first["states"][0]["states"][0]["transitions"][0]
        self.assertEqual(["start", "begin"], transition["events"])
        self.assertEqual(["work"], transition["targets"])
        self.assertEqual("raise", transition["executable"][0]["kind"])

    def test_duplicate_state_id_has_stable_diagnostic(self):
        with self.assertRaises(DiagnosticError) as caught:
            parse_file(ROOT / "tests/fixtures/invalid_duplicate.scxml")
        self.assertEqual("ESCX1003", caught.exception.diagnostics[0].code)

    def test_backend_registry_separates_front_end_from_targets(self):
        self.assertIn("c", names())
        self.assertIn("ir-json", names())
        machine = parse_file(ROOT / "tests/fixtures/structural.scxml")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "machine.json"
            get("ir-json").emit(machine, output, None)
            self.assertEqual(machine.to_dict(), json.loads(output.read_text(encoding="utf-8")))

if __name__ == "__main__": unittest.main()
