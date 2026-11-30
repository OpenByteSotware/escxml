import tempfile, unittest, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get

class Options:
    def __init__(self,name): self.name=name

class GeneratedCMakeIntegrationTests(unittest.TestCase):
    def test_generated_root_aggregates_multiple_machine_subdirectories(self):
        machine=parse_file(ROOT/"tests/fixtures/structural.scxml")
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)/"generated"
            get("c").emit(machine,out,Options("first_machine"))
            source=ROOT/"tests/fixtures/structural.scxml"
            second=Path(directory)/"second.scxml"
            second.write_text(source.read_text(encoding="utf-8"),encoding="utf-8")
            machine2=parse_file(second)
            get("c").emit(machine2,out,Options("second_machine"))
            aggregate=(out/"CMakeLists.txt").read_text(encoding="ascii")
            self.assertIn("ESCXML_GENERATED_CHILDREN",aggregate)
            self.assertIn("add_subdirectory",aggregate)
            self.assertTrue((out/"structural"/"CMakeLists.txt").is_file())
            self.assertTrue((out/"second"/"CMakeLists.txt").is_file())

    def test_root_cmake_builds_generated_tree_and_exports_include_root(self):
        text=(ROOT.parent/"CMakeLists.txt").read_text(encoding="utf-8")
        self.assertIn("ESCX_BUILD_GENERATED",text)
        self.assertIn("add_subdirectory(generated)",text)
        self.assertIn("${CMAKE_CURRENT_SOURCE_DIR}/generated",text)

if __name__=="__main__": unittest.main()
