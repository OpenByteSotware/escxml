"""Stage 6 inverse hyperbolic math lowering and arity."""
import unittest
from test_stage1_numeric_edges import NumericEdges

class InverseHyperbolic(unittest.TestCase):
    def test_lowering(self):
        for name in ('asinh','acosh','atanh'):
            with self.subTest(name=name):
                text=NumericEdges().emit('Math.%s(0.5)' % name)
                self.assertIn('ESCX_EcmaMath%s(' % name.title(),text)
                self.assertIn('static double ESCX_EcmaMath%s(double x)' % name.title(),text)
    def test_arity(self):
        for name in ('asinh','acosh','atanh'):
            for args in ('','1,2'):
                with self.subTest(name=name,args=args):
                    with self.assertRaises(ValueError): NumericEdges().emit('Math.%s(%s)'%(name,args))

if __name__=='__main__': unittest.main()
