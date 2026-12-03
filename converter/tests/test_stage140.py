import csv, json, pathlib, unittest
R=pathlib.Path(__file__).resolve().parents[2]
class Stage140Tests(unittest.TestCase):
 def test_lifecycle_batch_passes(self):
  d=json.loads((R/'conformance/results/stage140.json').read_text()); by={x['test_id']:x for x in d['results']}
  for n in ('407','409','413','417'): self.assertEqual('pass',by['test'+n]['verdict'])
  self.assertEqual({'pass':32,'fail':0,'skip':0,'error':0},d['summary'])
 def test_manifest_promoted(self):
  rows={r['assertion_id']:r for r in csv.DictReader((R/'conformance/W3C_IRP_MANIFEST.csv').open())}
  for n in ('407','409','413','417'): self.assertEqual('PASS-ADAPTED',rows[n]['disposition'])
 def test_provenance_recorded(self):
  s=(R/'conformance/w3c/provenance/SOURCES.csv').read_text()
  for n in ('407','409','413','417'): self.assertIn('test'+n+',https://www.w3.org/Voice/2013/scxml-irp/',s)
if __name__=='__main__': unittest.main()
