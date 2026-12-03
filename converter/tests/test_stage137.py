import json, pathlib, unittest
R=pathlib.Path(__file__).resolve().parents[2]
class Stage137Tests(unittest.TestCase):
 def test_transition_set_cluster(self):
  d=json.loads((R/'conformance/results/stage137.json').read_text()); self.assertTrue(d['summary']['fail']==0 and d['summary']['error']==0)
 def test_six_stage137_artifacts(self):
  for n in ('403','404','405','406','411'):
   self.assertTrue((R/f'generated/test{n}/test{n}_machine.c').exists())
if __name__=='__main__': unittest.main()
