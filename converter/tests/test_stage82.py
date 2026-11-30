import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.analyze import analyze
from escxml.backends.registry import get
class Options: name="structural"
class Stage82AnalysisTests(unittest.TestCase):
 def setUp(self): self.machine=parse_file(ROOT/"tests/fixtures/structural.scxml")
 def test_analysis_resolves_indices_events_and_storage(self):
  a=analyze(self.machine);self.assertEqual(9,a.storage.state_count);self.assertEqual(["start","begin"],a.events);self.assertGreaterEqual(a.storage.active_bytes,1)
  t=a.transitions[0];self.assertEqual("internal",t.declared_type);self.assertEqual("external",t.effective_type);self.assertTrue(t.entry_indices);self.assertTrue(t.exit_indices)
 def test_analysis_json_is_deterministic(self):
  self.assertEqual(analyze(self.machine).to_dict(),analyze(self.machine).to_dict())
 def test_c_backend_emits_c90_compilable_skeleton(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d);get("c").emit(self.machine,out,Options());generated=out/"structural";self.assertTrue((generated/"structural_machine.h").is_file());self.assertTrue((generated/"main.c").is_file());self.assertTrue((generated/"CMakeLists.txt").is_file());self.assertIn("ESCX_BYTE_T active_bits",(generated/"structural_machine.h").read_text());self.assertIn("add_executable(structural main.c)",(generated/"CMakeLists.txt").read_text());self.assertTrue((out/"CMakeLists.txt").is_file());self.assertIn("add_subdirectory",(out/"CMakeLists.txt").read_text())
if __name__=="__main__":unittest.main()
