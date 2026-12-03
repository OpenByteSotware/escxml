import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:name='w3c_test310'
class Stage111Tests(unittest.TestCase):
 def test_stage110_fixture_xml_entity_is_single_decoded(self):
  text=(ROOT/'tests/fixtures/stage110_regex_replace.scxml').read_text(encoding='utf-8')
  self.assertIn('[$&amp;]',text);self.assertNotIn('&amp;amp;',text)
 def test_w3c_310_in_predicate_generated_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage111_w3c_test310.scxml'),out,Options());g=out/'stage111_w3c_test310'
   code=(g/'w3c_test310_machine.c').read_text(encoding='ascii');self.assertIn('ESCX_StateMachineIsInState',code);self.assertIn('ESCX_RUNTIME_PROFILE_STRICT_O1',code)
   runner=Path(d)/'w3c_test310.c';runner.write_text('#include "w3c_test310_machine.h"\nint main(void){ESCX_StateMachine m;w3c_test310_Storage s;w3c_test310_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=w3c_test310_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[W3C_TEST310_DATA_RESULT]!=310.0)return 3;if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE)return 4;return 0;}\n',encoding='ascii')
   exe=Path(d)/'w3c_test310';src=[str(g/'w3c_test310_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(runner)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);self.assertEqual(0,subprocess.run([str(exe)]).returncode)
 def test_manifest_keeps_test310_mapped_until_official_template_is_vendored(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as stream: rows=list(csv.DictReader(stream))
  row=next(r for r in rows if r['assertion_id']=='310');self.assertEqual('PASS-ADAPTED',row['disposition']);self.assertIn('conformance/w3c/official',row['evidence'])
if __name__=='__main__':unittest.main()
