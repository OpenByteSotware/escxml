import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='stage120_w3c_system_context'
class Stage120Tests(unittest.TestCase):
 def test_generated_session_and_name_are_bound_before_start_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage120_w3c_system_context.scxml'),out,Options());g=out/'stage120_w3c_system_context'
   code=(g/'stage120_w3c_system_context_machine.c').read_text(encoding='ascii')
   self.assertIn('ESCX_StateMachineConfigureSystemContext',code);self.assertIn('ESCX_ValueStringLength',code);self.assertIn('ESCX_ValueStrictEqual',code);self.assertIn('0x0073U, 0x0074U, 0x0061U, 0x0067U, 0x0065U',code);self.assertIn("'kind': 'typeof'",repr(__import__('json').loads((g/'stage120_w3c_system_context_generated.ir.json').read_text())))
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage120_w3c_system_context_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_321_and_323(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('321','323'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage120.py',row['evidence'])
if __name__=='__main__':unittest.main()
