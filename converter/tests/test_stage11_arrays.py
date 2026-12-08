import unittest
from escxml.expressions import parse_expression

class Stage11Arrays(unittest.TestCase):
    def test_literal(self):
        self.assertEqual(len(parse_expression('[1,2,3]').tree.elts),3)
    def test_capacity(self):
        with self.assertRaises(ValueError): parse_expression('['+','.join(['1']*17)+']')
    def test_non_numeric_rejected(self):
        with self.assertRaises(ValueError): parse_expression('["x"]')
