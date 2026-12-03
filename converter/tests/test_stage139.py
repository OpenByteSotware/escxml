import csv, json, pathlib, unittest
R=pathlib.Path(__file__).resolve().parents[2]
class Stage139Tests(unittest.TestCase):
 def test_transition_domain_batch_passes(self):
  d=json.loads((R/'conformance/results/stage139.json').read_text()); by={x['test_id']:x for x in d['results']}
  for n in ('504','505','506','533'): self.assertEqual('pass',by['test'+n]['verdict'])
 def test_manifest_promoted(self):
  rows={r['assertion_id']:r for r in csv.DictReader((R/'conformance/W3C_IRP_MANIFEST.csv').open())}
  for n in ('504','505','506','533'): self.assertEqual('PASS-ADAPTED',rows[n]['disposition'])
if __name__=='__main__': unittest.main()
