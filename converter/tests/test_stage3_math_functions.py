"""Stage 3: C90 math function lowering and strict arity."""
import unittest
from test_stage1_numeric_edges import NumericEdges

class Stage3MathFunctions(unittest.TestCase):
    def test_supported_functions(self):
        for name in ('exp','log','sin','cos','tan','asin','acos','atan'):
            with self.subTest(name=name):
                self.assertIn(name+'(', NumericEdges().emit('Math.'+name+'(0.5)'))
        self.assertIn('atan2(', NumericEdges().emit('Math.atan2(1,2)'))

    def test_arity_validation(self):
        for expression in ('Math.log()', 'Math.sin(1,2)', 'Math.atan2(1)', 'Math.atan2(1,2,3)', 'Math.exp()'):
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError): NumericEdges().emit(expression)

if __name__ == '__main__': unittest.main()
