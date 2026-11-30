import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
from escxml.expressions import parse_expression
class Options: name='stage87_datamodel_in'
class Stage87Tests(unittest.TestCase):
 def generate(self):
  source=ROOT/'tests/fixtures/stage87_datamodel_in.scxml';d=tempfile.TemporaryDirectory();get('c').emit(parse_file(source),Path(d.name)/'generated',Options());return d,Path(d.name)/'generated'/'stage87_datamodel_in'
 def test_expression_parser_accepts_arithmetic_boolean_and_in(self):
  self.assertIsNotNone(parse_expression("count + 1 < limit && In('idle')"))
 def test_generated_c_contains_data_storage_assign_and_in(self):
  d,out=self.generate()
  try:
   h=(out/'stage87_datamodel_in_machine.h').read_text();c=(out/'stage87_datamodel_in_machine.c').read_text()
   self.assertIn('STAGE87_DATAMODEL_IN_VARIABLE_COUNT',h);self.assertIn('long data[2]',h)
   self.assertIn('ctx->data[0U]=(ctx->data[0U] + 1L)',c)
   self.assertIn('ESCX_StateMachineIsInState(m,(ESCX_BYTE_T)1U)',c)
  finally:d.cleanup()
 def test_generated_ir_records_datamodel(self):
  d,out=self.generate()
  try:
   ir=json.loads((out/'stage87_datamodel_in_generated.ir.json').read_text());self.assertEqual(2,ir['ir_version']);self.assertEqual(['count','limit'],[v['id'] for v in ir['datamodel']['variables']])
  finally:d.cleanup()
if __name__=='__main__':unittest.main()
