import tempfile, unittest, subprocess
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend

class TaggedExternalTests(unittest.TestCase):
    def test_mixed_arguments_and_header_c90(self):
        source='''<scxml xmlns="http://www.w3.org/2005/07/scxml" version="1.0" datamodel="ecmascript" initial="run"><datamodel><data id="result" expr="0"/></datamodel><state id="run"><onentry><script>result=ESCX_EXTV_mix(true, "hello", 2, result);</script></onentry></state></scxml>'''
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'typed.scxml';path.write_text(source)
            CBackend().emit(parse_file(path),tmp,SimpleNamespace(name=None))
            folder=Path(tmp)/'typed';text=(folder/'typed_machine.c').read_text();header=(folder/'ESCX_ExternalFunctions.h').read_text()
            self.assertIn('ESCX_Value ESCX_EXTV_mix(void *client_context, ESCX_Value arg0, ESCX_Value arg1, ESCX_Value arg2, ESCX_Value arg3);',header)
            self.assertIn('ESCX_EXTV_mix(ctx->user_context, ESCX_ValueBoolean(ESCX_TRUE)',text)
            subprocess.run(['gcc','-std=c90','-fsyntax-only','-I',str(Path(__file__).parents[2]/'include'),'-I',str(folder),str(folder/'typed_machine.c')],check=True)
