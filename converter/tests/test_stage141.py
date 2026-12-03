import csv,json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
IDS=('144','310','318','319')
class Stage141Tests(unittest.TestCase):
 def test_imported_harness_complete(self):
  report=json.loads((ROOT/'conformance/results/stage141.json').read_text())
  self.assertEqual({'pass':36,'fail':0,'skip':0,'error':0},report['summary'])
  by={r['test_id']:r for r in report['results']}
  for n in IDS:self.assertEqual('pass',by['test'+n]['verdict'])
 def test_provenance_and_manifest(self):
  with (ROOT/'conformance/W3C_IRP_MANIFEST.csv').open(newline='') as f: rows={r['assertion_id']:r for r in csv.DictReader(f)}
  for n in IDS:
   self.assertEqual('PASS-ADAPTED',rows[n]['disposition'])
   self.assertTrue((ROOT/f'conformance/w3c/official/ecmascript/test{n}.scxml').is_file())
 def test_self_checking_fallbacks(self):
  for n in IDS:
   text=(ROOT/f'conformance/w3c/official/ecmascript/test{n}.scxml').read_text()
   self.assertIn('target="pass"',text)
   self.assertIn('target="fail"',text)
if __name__=='__main__':unittest.main()
