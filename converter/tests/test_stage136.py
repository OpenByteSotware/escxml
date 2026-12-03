import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage136Tests(unittest.TestCase):
 def test_history_imports_pass(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  report=json.loads((ROOT/'conformance/results/stage136.json').read_text());self.assertEqual(19,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()));self.assertTrue(all(n in [r['test_id'] for r in rows] for n in ('test387','test579','test580','test388')))
 def test_generated_history_evidence(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()))
  for n in ('387','388','579','580'):self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
  for n in ('387','579','580','388'):
   c=(ROOT/'generated'/('test'+n)/('test'+n+'_machine.c')).read_text();self.assertIn('ESCX_StateMachineConfigureHistoryMap',c);self.assertIn('ESCX_STATE_HISTORY_SHALLOW',c)
  c579=(ROOT/'generated/test579/test579_machine.c').read_text();self.assertIn('_history_default_action_',c579)
  c580=(ROOT/'generated/test580/test580_machine.c').read_text();self.assertIn('ESCX_StateMachineIsInState',c580)
if __name__=='__main__':unittest.main()
