"""W3C 240: invoked child receives matching namelist values."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class InvokeNamelistRegression(unittest.TestCase):
    def test_namelist_copied_before_child_start(self):
        root=Path(__file__).resolve().parents[2]
        fixture=Path(__file__).parent/'fixtures'/'invoke_namelist_pass_fail.scxml'
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable,str(root/'converter'/'escxmlc.py'),str(fixture),'--backend','c','-o',output,'--name','invoke_namelist_pass_fail','--explicit-final','pass'],check=True)
            source=(Path(output)/fixture.stem/'invoke_namelist_pass_fail_machine.c').read_text()
            self.assertIn('ESCX_ValueAssign(c->string_data[0U],ESCX_VALUE_STRING_CAPACITY,((invoke_namelist_pass_fail_Context*)p->instance)->values[0U])',source)
            self.assertLess(source.index('ESCX_ValueAssign(c->string_data[0U]'),source.index('ESCX_StateMachineConfigureTimers(&s->invoke_machine_0'))

if __name__=='__main__': unittest.main()
