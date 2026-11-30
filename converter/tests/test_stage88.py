import json,tempfile,unittest,sys,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage88_late_binding'
class Stage88Tests(unittest.TestCase):
 def generate(self,d):
  out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage88_late_binding.scxml'),out,Options());return out/'stage88_late_binding'
 def test_late_binding_emits_state_data_initializer_and_runtime_configuration(self):
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d);code=(out/'stage88_late_binding_machine.c').read_text();header=(out/'stage88_late_binding_machine.h').read_text()
   self.assertIn('stage88_late_binding_data_init_0',code);self.assertIn('ESCX_DATA_BINDING_LATE',code);self.assertIn('data_initialized_bits',header)
   ir=json.loads((out/'stage88_late_binding_generated.ir.json').read_text());self.assertEqual('waiting',ir['datamodel']['variables'][1]['owner_state'])
 def test_late_binding_fixture_compiles_links_and_runs(self):
  if shutil.which('gcc') is None:self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=self.generate(d);exe=Path(d)/'machine';subprocess.run(['gcc','-std=c90','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(out/'main.c'),str(out/'stage88_late_binding_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)],check=True);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
