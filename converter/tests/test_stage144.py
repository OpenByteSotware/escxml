import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend
from escxml.expressions import parse_expression

class ExternalFunctionTests(unittest.TestCase):
    def test_external_scalar_codegen(self):
        fixture=Path(__file__).parent/'fixtures/stage144_external.scxml'
        with tempfile.TemporaryDirectory() as temp:
            CBackend().emit(parse_file(fixture),temp,SimpleNamespace(name=None))
            folder=Path(temp)/'stage144_external'
            generated=(folder/'stage144_external_machine.c').read_text()
            ir=(folder/'stage144_external_generated.ir.json').read_text()
            self.assertIn('#include "ESCX_ExternalFunctions.h"',generated)
            self.assertIn('double ESCX_EXT_double(double);',(folder/'ESCX_ExternalFunctions.h').read_text())
            self.assertIn('ESCX_EXT_double(21.0)',generated)
            self.assertIn('external_call',ir)
    def test_unlisted_functions_rejected(self):
        with self.assertRaises(ValueError):parse_expression('someUnknownFunction(3)')
    def test_external_arity_bound(self):
        with self.assertRaises(ValueError):parse_expression('ESCX_EXT_foo(1,2,3,4,5,6,7,8,9)')
    def test_external_inconsistent_arity(self):
        fixture=Path(__file__).parent/'fixtures/stage144_external.scxml'
        with tempfile.TemporaryDirectory() as source_dir:
            modified=Path(source_dir)/'stage144_external.scxml'
            modified.write_text(fixture.read_text().replace('ESCX_EXT_double(21)+1','ESCX_EXT_double(21)+ESCX_EXT_double(1,2)'))
            machine=parse_file(modified)
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError,'ESCX2692'):
                CBackend().emit(machine,temp,SimpleNamespace(name=None))
