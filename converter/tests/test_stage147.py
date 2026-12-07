"""Stage 147: end-to-end mandatory error-handling regression cases.
These are embedded adaptations, not byte-exact official W3C artifacts.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from escxml.parser import parse_file
from escxml.backends.c import CBackend

ROOT = Path(__file__).resolve().parents[2]
CASES = (
    ('159', 'stage114_w3c_executable_error', 'execute', 159),
    ('344', 'stage112_w3c_condition_error', 'condition', 344),
    ('401_402', 'stage127_w3c_error_queue', 'execute', 12),
)

class Stage147ErrorConformance(unittest.TestCase):
    def test_generated_c90_error_semantics(self):
        for assertion, name, callback, expected in CASES:
            with self.subTest(assertion=assertion), tempfile.TemporaryDirectory() as tmp:
                fixture = ROOT / 'converter/tests/fixtures' / (name + '.scxml')
                CBackend().emit(parse_file(fixture), tmp, SimpleNamespace(name=None))
                folder = Path(tmp) / name
                if callback == 'condition':
                    cb = 'static int bad(ESCX_StateMachine* m, ESCX_UINT16_T id, void* u) {(void)m;(void)id;(void)u;return -1;}'
                    setup = 'c.condition=bad;c.execute=0;'
                else:
                    cb = 'static int bad(ESCX_StateMachine* m, ESCX_UINT16_T id, void* u) {(void)m;(void)id;(void)u;return (int)ESCX_STATUS_CALLBACK_FAILED;}'
                    setup = 'c.condition=0;c.execute=bad;'
                # Assertions check the final data value, not just a successful start.
                # 159: the action after failure must not execute.
                # 344: failed condition must not select its transition.
                # 401/402: queued internal event precedes error.execution.
                code = '''#include "%s_machine.h"
%s
int main(void) {
 ESCX_StateMachine m; %s_Storage s; %s_Context c; ESCX_ProcessStatus r;
 c.user_context=0; %s
 r=%s_initialize(&m,&s,&c); if(r!=ESCX_STATUS_PROCESSED)return 1;
 r=ESCX_StateMachineStart(&m); if(r!=ESCX_STATUS_PROCESSED)return 2;
 if(c.data[%s_DATA_RESULT] != %.1f)return 3;
 if(ESCX_StateMachineIsFinished(&m)==ESCX_FALSE && %s)return 4;
 return 0;
}
''' % (name, cb, name, name, setup, name, name.upper(), float(expected), '1' if assertion != '401_402' else '0')
                runner = Path(tmp) / 'runner.c'
                runner.write_text(code, encoding='ascii')
                exe = Path(tmp) / 'run'
                cmd = ['gcc', '-std=c90', '-pedantic-errors', '-I'+str(ROOT/'include'), '-I'+str(folder), str(runner), str(folder/(name+'_machine.c'))]
                cmd += [str(ROOT/'src'/src) for src in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
                cmd += ['-lm','-o',str(exe)]
                built = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(built.returncode, 0, built.stderr)
                result = subprocess.run([str(exe)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == '__main__':
    unittest.main()
