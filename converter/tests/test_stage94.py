import subprocess, tempfile, unittest, sys, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_text, parse_file, DiagnosticError
from escxml.backends.registry import get
NS='http://www.w3.org/2005/07/scxml'
def doc(body,attrs=''):
 return '<scxml xmlns="%s" version="1.0" %s>%s</scxml>'%(NS,attrs,body)
class Options: name='stage94_semantic_validation'
class Stage94Tests(unittest.TestCase):
 def rejected(self,xml,code):
  with self.assertRaises(DiagnosticError) as error:parse_text(xml)
  self.assertIn(code,[d.code for d in error.exception.diagnostics])
 def test_reject_ignored_invoke(self):
  self.rejected(doc('<state id="s"><invoke type="scxml" src="child.scxml"/></state>'),'ESCX1094')
 def test_reject_ignored_donedata(self):
  self.rejected(doc('<final id="f"><donedata><param name="x" expr="42"/></donedata></final>'),'ESCX2294')
 def test_reject_foreach(self):
  self.rejected(doc('<state id="s"><onentry><foreach array="xs" item="x"/></onentry></state>'),'ESCX1094')
 def test_reject_root_script(self):
  self.rejected(doc('<script>abc</script><state id="s"/>'),'ESCX1094')
 def test_reject_version(self):
  self.rejected(doc('<state id="s"/>').replace('version="1.0"','version="2.0"'),'ESCX1095')
 def test_reject_multiple_root_initial(self):
  self.rejected(doc('<state id="a"/><state id="b"/>','initial="a b"'),'ESCX1096')
 def test_reject_nonchild_initial(self):
  self.rejected(doc('<state id="a"/><state id="b"/>','initial="a"').replace('id="a"','id="a" initial="b"'),'ESCX1097')
 def test_reject_history_without_default(self):
  self.rejected(doc('<state id="a"><history id="h"/><state id="b"/></state>'),'ESCX1098')
 def test_positive_fixture_generated_main_c90(self):
  if shutil.which('gcc') is None:self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage94_semantic_validation.scxml'),out,Options())
   g=out/'stage94_semantic_validation';exe=Path(d)/'machine'
   self.assertTrue((g/'main.c').exists())
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-Wmisleading-indentation','-I'+str(ROOT.parent/'include'),'-I'+str(g),str(g/'main.c'),str(g/'stage94_semantic_validation_machine.c'),str(ROOT.parent/'src/StateMachine.c'),str(ROOT.parent/'src/StateMachineEventQueue.c'),str(ROOT.parent/'src/AssertHandler.c'),'-o',str(exe)]
   result=subprocess.run(cmd,capture_output=True,text=True)
   self.assertEqual(0,result.returncode,result.stderr)
   self.assertEqual(0,subprocess.run([str(exe)],capture_output=True).returncode)
if __name__=='__main__':unittest.main()
