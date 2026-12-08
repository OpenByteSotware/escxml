"""Regression: generated math/time helpers must not emit C2124 constant zero division."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend

class Stage1MSVCC2124(unittest.TestCase):
    def test_no_constant_division_by_zero(self):
        fixture = Path(__file__).parent / 'fixtures' / 'stage_ecma_numeric_math_time.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            CBackend().emit(parse_file(fixture), tmp, SimpleNamespace(name=None, explicit_final='pass'))
            generated = Path(tmp) / 'stage_ecma_numeric_math_time' / 'stage_ecma_numeric_math_time_machine.c'
            text = generated.read_text()
            self.assertNotIn('0.0/0.0', text)
            self.assertNotIn('1.0/a', text)
            self.assertIn('ESCX_EcmaDateNow', text)
            self.assertIn('ESCX_EcmaMathMin', text)

if __name__ == '__main__':
    unittest.main()
