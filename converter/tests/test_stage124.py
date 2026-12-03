import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.analyze import analyze
from escxml.backends.registry import get
class Options:name='stage124_w3c_transition_domains'
class Stage124Tests(unittest.TestCase):
 def analysis(self):return analyze(parse_file(ROOT/'tests/fixtures/stage124_w3c_transition_domains.scxml'))
 def transition(self,a,source):return next(t for t in a.transitions if a.states[t.source_index].id==source)
 def names(self,a,indices):return [a.states[i].id for i in indices]
 def test_transition_domain_metadata_504_505_506_533(self):
  a=self.analysis()
  t=self.transition(a,'left504');self.assertEqual('external',t.effective_type);self.assertEqual('case504',a.states[t.domain_index].id);self.assertIn('left504',self.names(a,t.exit_indices));self.assertEqual(['right504'],self.names(a,t.entry_indices))
  t=self.transition(a,'source505');self.assertEqual('internal',t.effective_type);self.assertEqual('source505',a.states[t.domain_index].id);self.assertNotIn('source505',self.names(a,t.exit_indices));self.assertNotIn('source505',self.names(a,t.entry_indices))
  t=self.transition(a,'leaf506');self.assertEqual('external',t.effective_type);self.assertEqual('case506',a.states[t.domain_index].id)
  t=self.transition(a,'atomic533');self.assertEqual('internal',t.declared_type);self.assertEqual('external',t.effective_type);self.assertEqual('case533',a.states[t.domain_index].id);self.assertIn('atomic533',self.names(a,t.exit_indices));self.assertIn('atomic533',self.names(a,t.entry_indices))
 def test_generated_self_checking_native_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage124_w3c_transition_domains.scxml'),out,Options());g=out/'stage124_w3c_transition_domains';code=(g/'stage124_w3c_transition_domains_machine.c').read_text(encoding='ascii')
   self.assertIn('ESCX_StateMachineConfigureTransitionDomainMap',code);self.assertIn('ESCX_TRANSITION_INTERNAL',code);self.assertIn('ESCX_TRANSITION_EXTERNAL',code)
   exe=Path(d)/'run';src=[str(g/'main.c'),str(g/'stage124_w3c_transition_domains_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
 def test_manifest_tracks_transition_domain_cluster(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  for assertion in ('504','505','506','533'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertTrue(row['disposition'].startswith('PASS'));self.assertIn('conformance/w3c/official',row['evidence'])
if __name__=='__main__':unittest.main()
