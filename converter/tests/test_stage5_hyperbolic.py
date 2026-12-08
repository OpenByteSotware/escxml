"""Stage 5: ECMAScript hyperbolic math C90 lowering."""
import unittest
from test_stage1_numeric_edges import NumericEdges

class HyperbolicLowering(unittest.TestCase):
    def test_lowering(self):
        for name in ('sinh','cosh','tanh'):
            with self.subTest(name=name):
                self.assertIn(name+'(', NumericEdges().emit('Math.'+name+'(0.5)'))

    def test_invalid_arity(self):
        for name in ('sinh','cosh','tanh'):
            for args in ('', '1,2'):
                with self.subTest(name=name,args=args):
                    with self.assertRaises(ValueError):
                        NumericEdges().emit('Math.'+name+'('+args+')')

if __name__=='__main__': unittest.main()
