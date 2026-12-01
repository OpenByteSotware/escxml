"""Stage 92: generated transition selection and parallel conflict conformance."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get

NS = 'http://www.w3.org/2005/07/scxml'

class Options:
    def __init__(self, name): self.name = name

class Stage92Conformance(unittest.TestCase):
    def execute(self, states, event, expected):
        if shutil.which('gcc') is None: self.skipTest('gcc unavailable')
        name = 'stage92_selection'
        xml = '<scxml xmlns="%s" initial="root" datamodel="escxml-c"><datamodel><data id="result" expr="0"/><data id="enabled" expr="0"/></datamodel>%s</scxml>' % (NS, states)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / (name + '.scxml')
            source.write_text(xml, encoding='utf-8')
            out = Path(tmp) / 'generated'
            get('c').emit(parse_file(source), out, Options(name))
            generated = out / name
            code = (generated / (name + '_machine.c')).read_text(encoding='ascii')
            self.assertIn('ESCX_RUNTIME_PROFILE_STRICT_O1', code)
            runner = Path(tmp) / 'runner.c'
            runner.write_text('''#include "stage92_selection_machine.h"
int main(void) {
 ESCX_StateMachine m; stage92_selection_Storage s; stage92_selection_Context c;
 ESCX_ProcessStatus r;
 c.user_context=(void*)0;
 c.condition=(stage92_selection_ConditionCallback)0;
 c.execute=(stage92_selection_ExecutableCallback)0;
 r=stage92_selection_initialize(&m,&s,&c);
 if(r!=ESCX_STATUS_PROCESSED)return 10+(int)r;
 r=ESCX_StateMachineStart(&m);
 if(r!=ESCX_STATUS_PROCESSED)return 30+(int)r;
 %s
 if(c.data[0U]!=%dL)return 60;
 return 0;
}
''' % (('r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE92_SELECTION_EVENT_%s,(void*)0); if(r!=ESCX_STATUS_PROCESSED)return 50+(int)r;' % event) if event else '', expected), encoding='ascii')
            exe = Path(tmp) / 'run'
            cmd = ['gcc', '-std=c90', '-Wall', '-Wextra', '-Wpedantic', '-Wmisleading-indentation', '-I'+str(ROOT.parent/'include'), '-I'+str(generated), str(runner), str(generated/(name+'_machine.c')), str(ROOT.parent/'src/StateMachine.c'), str(ROOT.parent/'src/StateMachineEventQueue.c'), str(ROOT.parent/'src/AssertHandler.c'), '-o', str(exe)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            generated_warnings = [line for line in result.stderr.splitlines() if (name + '_machine.c:') in line and 'warning:' in line]
            self.assertEqual([], generated_warnings, result.stderr)
            result = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, 'exit=%s stderr=%s' % (result.returncode, result.stderr))

    def test_document_order_across_exact_prefix_and_wildcard(self):
        self.execute('''<state id="root"><transition event="alarm" cond="enabled == 0"><assign location="result" expr="21"/></transition><transition event="alarm.network" cond="enabled == 0"><assign location="result" expr="99"/></transition><transition event="*"><assign location="result" expr="98"/></transition></state>''', 'ALARM_NETWORK', 21)

    def test_false_guard_falls_through_exact_prefix_and_wildcard(self):
        self.execute('''<state id="root"><transition event="alarm.network" cond="enabled == 1"><assign location="result" expr="99"/></transition><transition event="alarm" cond="enabled == 0"><assign location="result" expr="22"/></transition><transition event="*"><assign location="result" expr="98"/></transition></state>''', 'ALARM_NETWORK', 22)

    def test_parallel_disjoint_targetless_transitions_both_execute(self):
        self.execute('''<parallel id="root"><state id="left"><transition event="go"><assign location="result" expr="result + 1"/></transition></state><state id="right"><transition event="go"><assign location="result" expr="result + 10"/></transition></state></parallel>''', 'GO', 11)

    def test_descendant_guard_wins_over_ancestor_despite_document_order(self):
        self.execute('''<state id="root" initial="leaf"><transition event="go"><assign location="result" expr="99"/></transition><state id="leaf"><transition event="go"><assign location="result" expr="23"/></transition></state></state>''', 'GO', 23)

if __name__ == '__main__': unittest.main()
