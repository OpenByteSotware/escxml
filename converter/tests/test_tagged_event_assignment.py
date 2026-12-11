import subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TaggedEventAssignment(unittest.TestCase):
    def test_event_data_assignment_reaches_pass(self):
        with tempfile.TemporaryDirectory() as d:
            fixture=ROOT/'tests/fixtures/tagged_event_assignment_pass_fail.scxml'
            cmd=[sys.executable,str(ROOT/'escxmlc.py'),str(fixture),'-o',d,'--backend','c','--explicit-final','pass']
            subprocess.run(cmd,check=True)
            g=Path(d)/'tagged_event_assignment_pass_fail'
            generated=(g/'tagged_event_assignment_pass_fail_machine.c').read_text()
            self.assertIn('ESCX_ValueAssign(ctx->string_data[',generated)
            self.assertIn('_current_event_data(m)',generated)
            project=ROOT.parent
            exe=Path(d)/'runner'
            subprocess.run(['g++','-std=c++17','-I'+str(project/'include'),'-I'+str(g),str(g/'main.cpp'),str(g/'tagged_event_assignment_pass_fail_machine.c'),*[str(project/'src'/f) for f in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')],'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
