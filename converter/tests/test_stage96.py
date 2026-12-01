import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from escxml import parse_file, parse_text, DiagnosticError
from escxml.backends.registry import get
class Options: name='stage96_ecmascript'
class Stage96Tests(unittest.TestCase):
 def test_script_lowers_to_language_neutral_assigns(self):
  m=parse_file(ROOT/'tests/fixtures/stage96_ecmascript.scxml')
  group=m.states[0].onentry[0]
  self.assertEqual('__script_group',group.kind)
  self.assertEqual(['1','counter + (2)','counter + 1','counter * 2'],[n.attributes['expr'] for n in group.children])
 def test_unsupported_dynamic_script_rejected(self):
  for script in ['eval("counter=1")','while (true) { counter++; }','counter = foo.bar']:
   xml='<scxml xmlns="http://www.w3.org/2005/07/scxml" datamodel="ecmascript"><state id="s"><onentry><script>%s</script></onentry></state></scxml>'%script
   with self.assertRaises(DiagnosticError) as error:parse_text(xml)
   self.assertIn('ESCX1296',[d.code for d in error.exception.diagnostics])
 def test_generated_main_and_datamodel_values(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(ROOT/'tests/fixtures/stage96_ecmascript.scxml'),out,Options())
   g=out/'stage96_ecmascript';ir=json.loads((g/'stage96_ecmascript_generated.ir.json').read_text())
   self.assertEqual(4,len([x for x in ir['operations'] if x['kind']=='assign']))
   runner=Path(d)/'runner.c'
   runner.write_text('#include "stage96_ecmascript_machine.h"\nint main(void){ESCX_StateMachine m;stage96_ecmascript_Storage s;stage96_ecmascript_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage96_ecmascript_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE96_ECMASCRIPT_DATA_COUNTER]!=4L)return 3;if(c.data[STAGE96_ECMASCRIPT_DATA_RESULT]!=8L)return 4;return 0;}\n')
   common=['gcc','-std=c90','-I'+str(ROOT.parent/'include'),'-I'+str(g)]
   sources=[str(g/'stage96_ecmascript_machine.c')]+[str(ROOT.parent/'src'/f) for f in ['StateMachine.c','StateMachineEventQueue.c','AssertHandler.c']]
   for main in [g/'main.c',runner]:
    exe=Path(d)/('exe'+str(len(str(main))))
    result=subprocess.run(common+[str(main)]+sources+['-o',str(exe)],capture_output=True,text=True)
    self.assertEqual(0,result.returncode,result.stderr)
    self.assertEqual(0,subprocess.run([str(exe)]).returncode)
if __name__=='__main__':unittest.main()
