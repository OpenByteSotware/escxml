import unittest
from test_stage1_numeric_edges import NumericEdges

class NumericExtensions(unittest.TestCase):
    def test_lowering(self):
        for method, args in [('log2','8'),('log10','100'),('hypot','3,4')]:
            text=NumericEdges().emit('Math.%s(%s)'%(method,args))
            self.assertIn('ESCX_EcmaMath'+method.title()+'(',text)
    def test_bad_arity(self):
        for expression in ('Math.log2()', 'Math.log10(1,2)', 'Math.hypot(1)', 'Math.hypot(1,2,3)'):
            with self.assertRaises(ValueError): NumericEdges().emit(expression)

if __name__=='__main__': unittest.main()
