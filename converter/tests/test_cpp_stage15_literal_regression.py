import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from escxml.backends.cpp import _comparison_operand
class LiteralRegression(unittest.TestCase):
 def test_reserved_literals(self):
  expected={'true':'booleanValue(true)','false':'booleanValue(false)','null':'nullValue()','undefined':'undefinedValue()','4':'numberValue(4)',"'hello'":'stringValue("hello")'}
  for source,fragment in expected.items():
   with self.subTest(source=source): self.assertIn(fragment,_comparison_operand(source))
 def test_variable(self):
  self.assertEqual(_comparison_operand('source'),'m.getValue("source")')
