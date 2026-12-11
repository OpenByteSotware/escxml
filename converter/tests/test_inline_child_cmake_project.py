import tempfile
import unittest
from pathlib import Path
from escxml.parser import parse_file
from escxml.backends.c import CBackend, ValueOptions

class InlineChildCMakeProjectTest(unittest.TestCase):
    def test_child_does_not_declare_nested_project_when_invoked(self):
        fixture=Path(__file__).parent/'fixtures/inline_invoke_pass_fail_230a.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)
            CBackend().emit(parse_file(fixture),output,ValueOptions('inline_parent'))
            children=list(output.glob('ix_*/CMakeLists.txt'))
            self.assertEqual(len(children),1)
            child=children[0].read_text()
            parent=(output/fixture.stem/'CMakeLists.txt').read_text()
            root=(output/'CMakeLists.txt').read_text()
            self.assertIn('if(NOT ESCXML_INLINE_CHILD)\n  project(',child)
            self.assertIn('if(NOT ESCXML_INLINE_CHILD)\n  add_executable(',child)
            self.assertIn('add_library(',child)
            self.assertIn('set(ESCXML_INLINE_CHILD TRUE)',parent)
            self.assertIn('unset(ESCXML_INLINE_CHILD)',parent)
            self.assertIn('target_link_libraries(',parent)
            self.assertIn('ESCXML_GENERATED_CHILD MATCHES',root)

if __name__=='__main__': unittest.main()
