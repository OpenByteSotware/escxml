import tempfile
import unittest
from pathlib import Path
from escxml.parser import parse_file
from escxml.backends.c import CBackend, ValueOptions

class InlineProjectCountTests(unittest.TestCase):
    def test_inline_child_is_library_only_and_not_aggregated(self):
        fixture=Path(__file__).parent/'fixtures/inline_invoke_pass_fail_230a.scxml'
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            CBackend().emit(parse_file(fixture),out,ValueOptions('test_parent'))
            children=list(out.glob('ix_*/CMakeLists.txt'))
            self.assertEqual(len(children),1)
            child=children[0].read_text()
            parent=(out/fixture.stem/'CMakeLists.txt').read_text()
            root=(out/'CMakeLists.txt').read_text()
            self.assertIn('if(NOT ESCXML_INLINE_CHILD)',child)
            self.assertIn('set(ESCXML_INLINE_CHILD TRUE)',parent)
            self.assertIn('continue()',root)
            self.assertLess(len(children[0].parent.name),20)

if __name__=='__main__': unittest.main()
