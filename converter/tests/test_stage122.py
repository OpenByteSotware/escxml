import csv,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.expressions import parse_expression
from escxml.backends.registry import get
class Options:name='stage122_w3c_event_metadata'
class Stage122Tests(unittest.TestCase):
 def test_all_event_metadata_fields_parse(self):
  for field in ('name','type','sendid','origin','origintype','invokeid','data'):
   self.assertIsNotNone(parse_expression('_event.%s === undefined'%field))
 def test_internal_event_metadata_self_check_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage122_w3c_event_metadata.scxml'),out,Options());g=out/'stage122_w3c_event_metadata';code=(g/'stage122_w3c_event_metadata_machine.c').read_text(encoding='ascii')
   for field in ('name','type','sendid','origin','origintype','invokeid','data'):self.assertIn('stage122_w3c_event_metadata_current_event_'+field,code)
   self.assertIn('ESCX_EVENT_TYPE_INTERNAL',code);self.assertIn('switch(e->name_id)',code);self.assertIn("_event.origintype === undefined",(ROOT/'tests/fixtures/stage122_w3c_event_metadata.scxml').read_text())
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage122_w3c_event_metadata_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
   ir=json.loads((g/'stage122_w3c_event_metadata_generated.ir.json').read_text());shown=repr(ir);self.assertIn("'property': 'name'",shown);self.assertIn("'property': 'origintype'",shown)
 def test_manifest_tracks_330(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  row=next(r for r in rows if r['assertion_id']=='330');self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage122.py',row['evidence'])
if __name__=='__main__':unittest.main()
