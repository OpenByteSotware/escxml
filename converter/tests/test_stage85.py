import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='content85'
SCXML='''<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><onentry><assign location="x" expr="1"/><log label="x" expr="x"/><if cond="a"><assign location="x" expr="2"/><elseif cond="b"><log label="b" expr="x"/></elseif><else><assign location="x" expr="3"/></else></if><send event="tick" target="#_internal" id="7" delay="25ms"/><cancel sendid="7"/></onentry><transition event="tick" target="f"/></state><final id="f"/></scxml>'''
class Stage85Tests(unittest.TestCase):
 def generate(self):
  d=tempfile.TemporaryDirectory(); src=Path(d.name)/'content.scxml';src.write_text(SCXML);get('c').emit(parse_file(src),Path(d.name)/'generated',Options());return d,Path(d.name)/'generated'/'content'
 def test_ir_contains_typed_assign_log_and_branch_conditions(self):
  d,out=self.generate()
  try:
   ir=json.loads((out/'content85_generated.ir.json').read_text()); kinds=[o['kind'] for o in ir['operations']]
   self.assertGreaterEqual(kinds.count('assign'),3);self.assertGreaterEqual(kinds.count('log'),2);self.assertEqual(2,kinds.count('cond'))
  finally:d.cleanup()
 def test_c_lowers_if_send_and_cancel(self):
  d,out=self.generate()
  try:
   code=(out/'content85_machine.c').read_text();self.assertIn('if(!matched)',code);self.assertIn('ESCX_StateMachineSendRequest',code);self.assertIn('ESCX_StateMachineCancelSend',code);self.assertIn('25UL',code)
  finally:d.cleanup()
if __name__=='__main__':unittest.main()
