"""W3C test330: event fields exist even when their values are undefined."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class EventPropertyPresence(unittest.TestCase):
    def test_generated_event_field_presence(self):
        root=Path(__file__).resolve().parents[2]
        fixture=Path(__file__).parent/'fixtures'/'event_property_presence_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable,str(root/'converter'/'escxmlc.py'),str(fixture),'--backend','c','-o',tmp,'--name','event_property_presence_pass_fail','--explicit-final','pass'],check=True)
            source=(Path(tmp)/fixture.stem/'event_property_presence_pass_fail_machine.c').read_text()
            self.assertIn('ESCX_StateMachineGetCurrentEvent(m)->name_id!=ESCX_NO_EVENT',source)
            self.assertNotIn('condition(m,(ESCX_UINT16_T)',source)

if __name__=='__main__': unittest.main()
