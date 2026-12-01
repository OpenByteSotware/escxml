"""Stage 95: reject metadata that cannot fit the embedded runtime ABI."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text
from escxml.backends.registry import get
class Options:
    name='stage95_limits'
NS='http://www.w3.org/2005/07/scxml'
class Stage95Tests(unittest.TestCase):
    def reject(self,xml,reason):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,reason):
                get('c').emit(parse_text(xml),Path(d)/'generated',Options())
    def test_reject_255_user_states_plus_reserved_zero(self):
        xml='<scxml xmlns="%s">%s</scxml>'%(NS,''.join('<state id="s%d"/>'%i for i in range(255)))
        self.reject(xml,'ESCX1195.*states')
    def test_reject_event_id_overflow(self):
        transitions=''.join('<transition event="e%d"/>'%i for i in range(255))
        xml='<scxml xmlns="%s"><state id="s">%s</state></scxml>'%(NS,transitions)
        self.reject(xml,'ESCX1195.*events')
    def test_reject_transition_document_order_overflow(self):
        transitions=''.join('<transition event="go"/>' for _ in range(256))
        xml='<scxml xmlns="%s"><state id="root">%s</state></scxml>'%(NS,transitions)
        self.reject(xml,'ESCX1195.*document-order')
    def test_generated_main_compiles_links_and_starts(self):
        if shutil.which('gcc') is None:self.skipTest('gcc unavailable')
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage95_limits.scxml'),out,Options())
            g=out/'stage95_limits';exe=Path(d)/'machine'
            cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(g/'main.c'),str(g/'stage95_limits_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(0,result.returncode,result.stderr)
            self.assertEqual(0,subprocess.run([str(exe)],capture_output=True).returncode)
if __name__=='__main__':unittest.main()
