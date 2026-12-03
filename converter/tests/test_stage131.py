import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage131Tests(unittest.TestCase):
 def test_import_registry_results_and_positive_pass_checks(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()))
  self.assertEqual(['test355','test576','test364','test375','test376','test377','test378'],[r['test_id'] for r in rows[:7]])
  report=json.loads((ROOT/'conformance/results/stage131.json').read_text())
  self.assertEqual(7,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  for n in ('375','376','377','378'):
   main=(ROOT/'generated'/('test'+n)/'main.c')
   if main.exists():self.assertIn('STATE_PASS',main.read_text())
 def test_manifest_tracks_new_batch_as_adapted(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()))
  for n in ('375','376','377','378'):
   self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
if __name__=='__main__':unittest.main()
