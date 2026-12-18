"""Regression: invoke parameters must be carried into child C storage."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from escxml.parser import parse_file
from escxml.backends.c import CBackend


class InvokeParamsRegression(unittest.TestCase):
    def test_child_param_is_emitted_before_child_start(self):
        fixture = Path(__file__).resolve().parent / 'fixtures' / 'invoke_param_parent.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            CBackend().emit(parse_file(fixture), Path(tmp), type('Options', (), {'name': 'invoke_param_parent', 'explicit_final': 'pass'})())
            source = (Path(tmp) / 'invoke_param_parent' / 'invoke_param_parent_machine.c').read_text()
            self.assertIn('c->values[0U]=ESCX_ValueNumber(1.0);', source)
            self.assertLess(source.index('c->values[0U]=ESCX_ValueNumber(1.0);'), source.index('ESCX_StateMachineConfigureTimers(&s->invoke_machine_0'))


if __name__ == '__main__':
    unittest.main()
