import unittest
from escxml.c_format import format_generated_c
class FormattingTests(unittest.TestCase):
 def test_statements_and_literals(self):
  s='int f(void){int a=0;a++;return a;}\nconst char *s="a;b";\n'
  x=format_generated_c(s)
  self.assertIn('int a=0;\na++;\nreturn a;',x)
  self.assertIn('"a;b"',x)
 def test_for_header_and_comments(self):
  s='for(i=0;i<3;i++){x++;}/* a;b */ // a;b\n'
  x=format_generated_c(s)
  self.assertIn('for(i=0;i<3;i++)',x)
  self.assertIn('/* a;b */',x)
