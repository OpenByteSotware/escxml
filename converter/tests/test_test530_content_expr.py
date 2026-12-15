import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from escxml.parser import parse_text
from escxml.diagnostics import DiagnosticError

NS = 'xmlns="http://www.w3.org/2005/07/scxml"'

class Test530ContentExpr(unittest.TestCase):
    def test_unconditional_embedded_document(self):
        source = pathlib.Path(__file__).resolve().parents[2] / 'conformance/w3c/mandatory/Auto/test530.scxml'
        if not source.exists():
            source = pathlib.Path('/mnt/data/test530_original.scxml')
        machine = parse_text(source.read_text(), str(source))
        self.assertTrue(machine.states[0].invokes[0].inline_xml)
        self.assertEqual('send', machine.states[0].onentry[0].kind)

    def test_unknown_expression_rejected(self):
        xml = f'<scxml {NS} initial="s"><state id="s"><invoke type="scxml"><content expr="missing"/></invoke></state></scxml>'
        with self.assertRaises(DiagnosticError) as error:
            parse_text(xml, 'missing.scxml')
        self.assertIn('ESCX2494', str(error.exception))

if __name__ == '__main__':
    unittest.main()
