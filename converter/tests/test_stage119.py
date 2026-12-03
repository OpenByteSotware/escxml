import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage119_w3c_event_scope'
class Stage119Tests(unittest.TestCase):
 def test_event_data_unbound_at_initialization_and_bound_during_event(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  self.assertIsNotNone(parse_expression('_event.data === undefined'))
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage119_w3c_event_scope.scxml'),out,Options());g=out/'stage119_w3c_event_scope'
   code=(g/'stage119_w3c_event_scope_machine.c').read_text(encoding='ascii')
   self.assertIn('ESCX_StateMachineGetCurrentEvent',code);self.assertIn('ESCX_ValueUndefined()',code);self.assertIn('ESCX_ValueStrictEqual',code)
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage119_w3c_event_scope_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_318_and_319(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('318','319'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('PASS-ADAPTED',row['disposition']);self.assertIn('conformance/w3c/official',row['evidence'])
if __name__=='__main__':unittest.main()
