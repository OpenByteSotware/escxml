import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='structural'
class Stage83Tests(unittest.TestCase):
 def test_generated_ir_and_c_lower_raise_and_callbacks(self):
  with tempfile.TemporaryDirectory() as d:
   source=Path(d)/'input.scxml'; source.write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><transition event="go" cond="ready" target="f"><raise event="started"/></transition></state><final id="f"/></scxml>')
   m=parse_file(source)
   get('c').emit(m,Path(d),Options()); out=next(Path(d).rglob('structural_generated.ir.json')).parent
   ir=json.loads((out/'structural_generated.ir.json').read_text())
   self.assertEqual('escxml.generated-ir',ir['schema'])
   self.assertIn('started',[e['name'] for e in ir['events']])
   self.assertTrue(any(op['kind']=='cond' for op in ir['operations']))
   code=(out/'structural_machine.c').read_text()
   self.assertIn('structural_Context',code)
if __name__=='__main__':unittest.main()
