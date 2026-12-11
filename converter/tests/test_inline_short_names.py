import re
import tempfile
import unittest
from pathlib import Path
from escxml.parser import parse_file
from escxml.backends.c import CBackend, ValueOptions

ROOT=Path(__file__).resolve().parent

class InlineShortNamesTests(unittest.TestCase):
    def test_short_stable_distinct_inline_names(self):
        fixture=ROOT/'fixtures/inline_invoke_pass_fail.scxml'
        original=fixture.read_text()
        # Two inline invocations with separate ordinal identifiers.
        import xml.etree.ElementTree as ET
        root=ET.fromstring(original)
        ns='{http://www.w3.org/2005/07/scxml}'
        state=root.find(ns+'state')
        import copy
        state.insert(1,copy.deepcopy(state.find(ns+'invoke')))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'two_inline.scxml'
            path.write_bytes(ET.tostring(root,encoding='utf-8'))
            def generate(out):
                CBackend().emit(parse_file(path),out,ValueOptions('main'))
                return sorted(p.name for p in out.iterdir() if p.is_dir() and p.name.startswith('ix_'))
            first=generate(Path(tmp)/'out1')
            second=generate(Path(tmp)/'out2')
            self.assertEqual(first,second)
            self.assertEqual(len(first),2)
            self.assertEqual(len(set(first)),2)
            self.assertTrue(all(re.fullmatch(r'ix_[0-9a-f]{12}', n) for n in first))

if __name__=='__main__': unittest.main()
