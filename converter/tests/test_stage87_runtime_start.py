import subprocess,tempfile,unittest,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options: name='stage87_datamodel_in'
class Stage87RuntimeStartTests(unittest.TestCase):
 def test_generated_fixture_compiles_links_initializes_and_starts(self):
  if shutil.which('gcc') is None: self.skipTest('gcc is not available')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage87_datamodel_in.scxml'),out,Options());g=out/'stage87_datamodel_in';exe=Path(d)/'machine'
   subprocess.run(['gcc','-std=c90','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(g/'main.c'),str(g/'stage87_datamodel_in_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)],check=True)
   self.assertEqual(0,subprocess.run([str(exe)],check=False).returncode)
if __name__=='__main__':unittest.main()
