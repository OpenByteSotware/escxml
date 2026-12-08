import unittest
from test_stage1_numeric_edges import NumericEdges

class SmallArgumentMath(unittest.TestCase):
    def test_lowering_and_helper(self):
        for method, helper in (('expm1','Expm1'),('log1p','Log1P')):
            with self.subTest(method=method):
                text=NumericEdges().emit('Math.%s(0.000001)'%method)
                self.assertIn('ESCX_EcmaMath%s('%helper,text)
                self.assertIn('static double ESCX_EcmaMath%s(double x)'%helper,text)
    def test_arity(self):
        for method in ('expm1','log1p'):
            for args in ('','1,2'):
                with self.subTest(method=method,args=args):
                    with self.assertRaises(ValueError): NumericEdges().emit('Math.%s(%s)'%(method,args))

if __name__=='__main__': unittest.main()
