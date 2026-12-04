import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend

ROOT=Path(__file__).parents[2]
class FunctionIdTests(unittest.TestCase):
    def test_generated_id_dispatch_compiles(self):
        source='''<scxml xmlns="http://www.w3.org/2005/07/scxml" version="1.0" datamodel="ecmascript" initial="run"><datamodel><data id="result" expr="0"/></datamodel><state id="run"><onentry><script>result=ESCX_EXTV_mix(true, "hello", 2, result);</script></onentry></state></scxml>'''
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'id.scxml';path.write_text(source)
            CBackend().emit(parse_file(path),tmp,SimpleNamespace(name=None))
            folder=Path(tmp)/'id'
            header=(folder/'ESCX_ExternalFunctions.h').read_text()
            self.assertIn('#define ESCX_EXTV_mix_ID 0U',header)
            text=(folder/'id_machine.c').read_text()
            self.assertIn('ESCX_ExternalFunctionCall(ctx->external_function,id,arguments',text)
            subprocess.run(['gcc','-std=c90','-pedantic-errors','-fsyntax-only','-I',str(ROOT/'include'),'-I',str(folder),str(folder/'id_machine.c')],check=True)
    def test_engine_callback_compiles(self):
        subprocess.run(['gcc','-std=c90','-pedantic-errors','-fsyntax-only','-I',str(ROOT/'include'),str(ROOT/'src/StateMachine.c')],check=True)

class StrictMissingCallbackTests(unittest.TestCase):
    def test_missing_callback_reports_execution_error(self):
        source='''<scxml xmlns="http://www.w3.org/2005/07/scxml" version="1.0" datamodel="ecmascript" initial="run"><datamodel><data id="result" expr="0"/></datamodel><state id="run"><onentry><script>result=ESCX_EXTV_missing(1);</script></onentry></state></scxml>'''
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'missing.scxml'; path.write_text(source)
            CBackend().emit(parse_file(path),tmp,SimpleNamespace(name=None))
            folder=Path(tmp)/'missing'
            text=(folder/'missing_machine.c').read_text()
            self.assertIn('ESCX_StateMachineReportError(ctx->machine,ESCX_ERROR_EXECUTION,ESCX_STATUS_CALLBACK_FAILED)',text)
            self.assertIn('ESCX_StateMachine* machine;', (folder/'missing_machine.h').read_text())
            subprocess.run(['gcc','-std=c90','-pedantic-errors','-fsyntax-only','-I',str(ROOT/'include'),'-I',str(folder),str(folder/'missing_machine.c')],check=True)
