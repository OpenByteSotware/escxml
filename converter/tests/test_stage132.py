import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage132Tests(unittest.TestCase):
 def test_completion_imports_build_and_pass(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  report=json.loads((ROOT/'conformance/results/stage132.json').read_text())
  self.assertEqual(9,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()))
  self.assertEqual(['test372','test570'],[r['test_id'] for r in rows[-6:-4]])
 def test_manifest_and_positive_pass_verdicts(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()))
  for n in ('372','570'):
   self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
   main=ROOT/'generated'/('test'+n)/'main.c'
   if main.exists():self.assertIn('STATE_PASS',main.read_text())
if __name__=='__main__':unittest.main()
