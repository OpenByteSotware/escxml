import unittest
from pathlib import Path
from escxml import parse_file, parse_text, DiagnosticError

NS = 'http://www.w3.org/2005/07/scxml'
class InvokeProcessorUriTests(unittest.TestCase):
    def test_inline_processor_uri_aliases(self):
        for uri in ('scxml', 'http://www.w3.org/TR/scxml', 'http://www.w3.org/TR/scxml/'):
            with self.subTest(uri=uri):
                xml = ('<scxml xmlns="%s" version="1.0" initial="s">'
                       '<state id="s"><invoke type="%s"><content>'
                       '<scxml xmlns="%s" version="1.0" initial="c">'
                       '<final id="c"/></scxml></content></invoke></state>'
                       '<final id="pass"/><final id="fail"/></scxml>') % (NS, uri, NS)
                machine = parse_text(xml)
                self.assertEqual(1, len(machine.states[0].invokes))
                self.assertIn('<', machine.states[0].invokes[0].inline_xml)
    def test_non_scxml_processor_rejected(self):
        xml = ('<scxml xmlns="%s" version="1.0"><state id="s">'
               '<invoke type="http://invalid.example/processor"><content>'
               '<scxml xmlns="%s" version="1.0"><final id="x"/>'
               '</scxml></content></invoke></state></scxml>') % (NS, NS)
        with self.assertRaises(DiagnosticError) as error:
            parse_text(xml)
        self.assertIn('ESCX2494', [d.code for d in error.exception.diagnostics])
    def test_original_230a_is_accepted_by_parser(self):
        path = Path(__file__).resolve().parents[2] / 'conformance/w3c/mandatory/ManualAsAuto/test230a.scxml'
        machine = parse_file(path)
        self.assertEqual(1, len(machine.states[0].invokes))
        self.assertTrue(machine.states[0].invokes[0].autoforward)
if __name__ == '__main__':
    unittest.main()
