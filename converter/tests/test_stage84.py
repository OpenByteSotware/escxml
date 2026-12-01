import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='guard_chain'
class Stage84GuardChainTests(unittest.TestCase):
 def generate(self,text):
  directory=tempfile.TemporaryDirectory(); source=Path(directory.name)/'chain.scxml'; source.write_text(text,encoding='utf-8')
  get('c').emit(parse_file(source),Path(directory.name)/'generated',Options())
  out=Path(directory.name)/'generated'/'chain'; return directory,out
 def test_same_event_transitions_share_document_order_selector(self):
  d,out=self.generate('<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><transition event="go" cond="first" target="a"/><transition event="go" cond="second" target="b"/><transition event="go" target="c"/></state><final id="a"/><final id="b"/><final id="c"/></scxml>')
  try:
   code=(out/'guard_chain_machine.c').read_text(encoding='ascii')
   self.assertEqual(1,code.count('static int guard_chain_selector_'))
   self.assertLess(code.index('ESCX_UINT16_T)0U'),code.index('ESCX_UINT16_T)1U'))
   self.assertIn('*id=2U; return',code)
   self.assertIn('guard_chain_selectors[1]',code)
   ir=json.loads((out/'guard_chain_generated.ir.json').read_text())
   self.assertEqual(['first','second'],[op['text'] for op in ir['operations'] if op['kind']=='cond'])
  finally: d.cleanup()
 def test_eventless_candidate_chain_is_not_overwritten(self):
  d,out=self.generate('<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="s"><state id="s"><transition cond="first" target="a"/><transition target="b"/></state><final id="a"/><final id="b"/></scxml>')
  try:
   code=(out/'guard_chain_machine.c').read_text(encoding='ascii')
   self.assertEqual(1,code.count('static int guard_chain_selector_'))
   self.assertIn('guard_chain_fast_eventless',code)
  finally: d.cleanup()
if __name__=='__main__': unittest.main()
