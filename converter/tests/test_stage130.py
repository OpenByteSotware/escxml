import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class T(unittest.TestCase):
 def test_import_hash_build_registry_and_harness(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  rows=list(csv.DictReader((ROOT/'conformance/W3C_TEST_REGISTRY.csv').open()));self.assertEqual(['test355','test576','test364'],[r['test_id'] for r in rows[:3]])
  report=json.loads((ROOT/'conformance/results/stage130.json').read_text());self.assertEqual(3,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
 def test_manifest_is_honest_about_adapted_not_byte_exact(self):
  rows=list(csv.DictReader((ROOT/'conformance/W3C_IRP_MANIFEST.csv').open()));
  for a in ('355','576','364'):self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==a)['disposition'])
if __name__=='__main__':unittest.main()
