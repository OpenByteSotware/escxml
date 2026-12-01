"""Stage 93: SCXML prefix wildcard event descriptors, native C90 conformance."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:
    name='stage93_prefix'
class Stage93Tests(unittest.TestCase):
    def run_case(self,transitions,event,expected):
        if not shutil.which('gcc'):self.skipTest('gcc unavailable')
        xml=('''<scxml xmlns="http://www.w3.org/2005/07/scxml" initial="root" datamodel="escxml-c"><datamodel><data id="value" expr="0"/></datamodel><state id="root">%s</state></scxml>'''%transitions)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'stage93_prefix.scxml';source.write_text(xml,encoding='utf-8')
            get('c').emit(parse_file(source),root/'generated',Options())
            out=root/'generated'/'stage93_prefix'
            runner=root/'runner.c'
            runner.write_text('''#include "stage93_prefix_machine.h"
int main(void){ESCX_StateMachine m;stage93_prefix_Storage s;stage93_prefix_Context c;ESCX_ProcessStatus r;c.user_context=(void*)0;c.condition=(stage93_prefix_ConditionCallback)0;c.execute=(stage93_prefix_ExecutableCallback)0;r=stage93_prefix_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 10+(int)r;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 30+(int)r;r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE93_PREFIX_EVENT_%s,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 50+(int)r;if(c.data[0U]!=%dL)return 60;return 0;}
'''%(event,expected),encoding='ascii')
            exe=root/'machine'
            cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(out),str(runner),str(out/'stage93_prefix_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(0,result.returncode,result.stderr)
            self.assertNotIn('stage93_prefix_machine.c:',result.stderr)
            self.assertEqual(0,subprocess.run([str(exe)],capture_output=True).returncode)
    def test_prefix_star_matches_descendant_event(self):
        self.run_case('''<transition event="alarm.*"><assign location="value" expr="7"/></transition><transition event="alarm.network.timeout" cond="false"/>''','ALARM_NETWORK_TIMEOUT',7)
    def test_prefix_star_does_not_match_unrelated_event(self):
        self.run_case('''<transition event="alarm.*"><assign location="value" expr="7"/></transition><transition event="other" cond="false"/>''','OTHER',0)
    def test_prefix_star_guard_falls_through_to_wildcard(self):
        self.run_case('''<transition event="alarm.*" cond="false"><assign location="value" expr="7"/></transition><transition event="*"><assign location="value" expr="9"/></transition><transition event="alarm.network" cond="false"/>''','ALARM_NETWORK',9)
if __name__=='__main__':unittest.main()
