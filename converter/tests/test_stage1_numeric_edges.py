"""Stage 1 ECMAScript numeric lowering regressions."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend

class NumericEdges(unittest.TestCase):
    def emit(self, expression):
        template = '''<scxml xmlns="http://www.w3.org/2005/07/scxml" version="1.0" datamodel="ecmascript" initial="s"><datamodel><data id="x" expr="0"/></datamodel><state id="s"><onentry><assign location="x" expr="%s"/></onentry><transition target="pass"/></state><final id="pass"/></scxml>'''
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'numeric.scxml'
            src.write_text(template % expression)
            CBackend().emit(parse_file(src), tmp, SimpleNamespace(name=None, explicit_final='pass'))
            return (Path(tmp) / 'numeric' / 'numeric_machine.c').read_text()

    def test_round_uses_ecmascript_helper(self):
        text = self.emit('Math.round(-0.25)')
        self.assertIn('ESCX_EcmaMathRound(', text)
        self.assertIn('return -0.0;', text)

    def test_sign_and_cbrt_lowering(self):
        self.assertIn('ESCX_EcmaMathSign(', self.emit('Math.sign(-4)'))
        self.assertIn('ESCX_EcmaMathCbrt(', self.emit('Math.cbrt(-8)'))

    def test_wrong_arity_rejected(self):
        for expression in ('Math.pow(2)', 'Math.round(1,2)', 'Math.min(1)', 'Math.abs()', 'Math.sqrt(1,2)', 'Math.sign()', 'Math.cbrt(1,2)'):
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    self.emit(expression)

if __name__ == '__main__':
    unittest.main()
