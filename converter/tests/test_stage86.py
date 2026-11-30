import json,tempfile,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='events86'
SCXML='''<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="root"><state id="root" initial="leaf"><transition event="alarm" target="done"/><transition event="*" target="wild"/><state id="leaf"><transition event="error.platform" target="done"/></state></state><final id="done"/><final id="wild"/></scxml>'''
class Stage86Tests(unittest.TestCase):
 def generate(self):
  d=tempfile.TemporaryDirectory();src=Path(d.name)/'events.scxml';src.write_text(SCXML);get('c').emit(parse_file(src),Path(d.name)/'generated',Options());return d,Path(d.name)/'generated'/'events'
 def test_ir_contains_prefix_parent_and_wildcard(self):
  d,out=self.generate()
  try:
   ir=json.loads((out/'events86_generated.ir.json').read_text()); by={e['name']:e for e in ir['events']}
   self.assertIn('error',by);self.assertEqual(by['error']['id'],by['error.platform']['parent_id']);self.assertTrue(by['*']['wildcard'])
  finally:d.cleanup()
 def test_c_configures_matching_and_effective_fast_tables(self):
  d,out=self.generate()
  try:
   code=(out/'events86_machine.c').read_text();self.assertIn('events86_event_parent',code);self.assertIn('ESCX_StateMachineConfigureEventMatching',code);self.assertIn('events86_fast_slot_selector',code);self.assertIn('events86_fast_eventless',code)
  finally:d.cleanup()
if __name__=='__main__':unittest.main()
