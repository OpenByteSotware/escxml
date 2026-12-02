import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file,parse_text,DiagnosticError
from escxml.backends.registry import get
class Options:name='stage121_w3c_system_variables'
class Stage121Tests(unittest.TestCase):
 def test_ioprocessors_bound_and_generated_main_passes_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage121_w3c_system_variables.scxml'),out,Options());g=out/'stage121_w3c_system_variables';code=(g/'stage121_w3c_system_variables_machine.c').read_text()
   self.assertIn('stage121_w3c_system_variables_io_processors',code);self.assertIn('system_context.io_processors=(const void*)stage121_w3c_system_variables_io_processors',code)
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage121_w3c_system_variables_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_system_variables_are_read_only(self):
  for name in ('_sessionid','_name','_event','_ioprocessors'):
   xml='<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="s"><onentry><assign location="%s" expr="1"/></onentry></state></scxml>'%name
   with self.assertRaises(DiagnosticError) as e:parse_text(xml)
   self.assertIn('ESCX2394',[d.code for d in e.exception.diagnostics])
 def test_manifest_tracks_325_and_329(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  for assertion in ('325','329'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertEqual('MAPPED',row['disposition']);self.assertIn('test_stage121.py',row['evidence'])
if __name__=='__main__':unittest.main()
