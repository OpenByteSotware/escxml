import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage135Tests(unittest.TestCase):
 def test_initial_and_targetless_imports_pass(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  report=json.loads((ROOT/'conformance/results/stage135.json').read_text());self.assertEqual(15,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()));self.assertEqual(['test412','test503'],[r['test_id'] for r in rows if r['test_id'] in ('test412','test503')])
 def test_generated_semantic_evidence(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()))
  for n in ('412','503'):self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
  c412=(ROOT/'generated/test412/test412_machine.c').read_text();self.assertIn('_initial_action_',c412);self.assertIn('ESCX_ValueNumber(1.0)',c412);self.assertIn('* 10.0) + 2.0',c412);self.assertIn('* 10.0) + 3.0',c412);self.assertIn('_initial_action_0',c412[c412.index('_states'):])
  c503=(ROOT/'generated/test503/test503_machine.c').read_text();self.assertIn('ESCX_TRANSITION_TARGETLESS',c503);self.assertIn('{ ESCX_NO_PLAN, ESCX_NO_PLAN',c503)
if __name__=='__main__':unittest.main()
