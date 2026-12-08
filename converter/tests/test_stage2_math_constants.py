"""Stage 2: ECMAScript Math constants are C90 double literals."""
import unittest
from test_stage1_numeric_edges import NumericEdges

class MathConstants(unittest.TestCase):
    def test_all_constants(self):
        expected={'E':'2.7182818284590452354','LN2':'0.69314718055994530942','LN10':'2.30258509299404568402','LOG2E':'1.44269504088896340736','LOG10E':'0.43429448190325182765','PI':'3.14159265358979323846','SQRT1_2':'0.70710678118654752440','SQRT2':'1.41421356237309504880'}
        for name,literal in expected.items():
            with self.subTest(name=name):
                self.assertIn(literal,NumericEdges().emit('Math.'+name))
    def test_unknown_constant_rejected(self):
        with self.assertRaises(ValueError): NumericEdges().emit('Math.NOT_A_CONSTANT')
