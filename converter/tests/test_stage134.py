import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class Stage134Tests(unittest.TestCase):
 def test_event_matching_imports_pass(self):
  subprocess.run([sys.executable,str(ROOT/'conformance/w3c/import_w3c.py'),'--root',str(ROOT),'--verify-only'],check=True)
  report=json.loads((ROOT/'conformance/results/stage134.json').read_text());self.assertEqual(13,report['summary']['pass']);self.assertEqual(0,report['summary']['fail']);self.assertEqual(0,report['summary']['error'])
  with (ROOT/'conformance/W3C_TEST_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
  self.assertEqual(['test396','test399'],[r['test_id'] for r in rows[11:13]])
 def test_exact_prefix_and_wildcard_generated_tables(self):
  with (ROOT/'conformance/W3C_IRP_MANIFEST.csv').open() as f:rows=list(csv.DictReader(f))
  for n in ('396','399'):
   self.assertEqual('PASS-ADAPTED',next(r for r in rows if r['assertion_id']==n)['disposition'])
   code=(ROOT/'generated'/('test'+n)/('test'+n+'_machine.c')).read_text();self.assertIn('_event_parent',code);self.assertIn('_fast_slot_selector',code)
  main=(ROOT/'generated/test399/main.c').read_text();self.assertIn('STATE_FAIL',main)
if __name__=='__main__':unittest.main()
