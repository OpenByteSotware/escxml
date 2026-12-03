import shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class O:
 def __init__(self,name):self.name=name
class T(unittest.TestCase):
 def test_remap_donedata_and_cmake_dependency_c90(self):
  if not shutil.which('gcc'):self.skipTest('gcc')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'g';get('c').emit(parse_file(ROOT/'tests/fixtures/stage129_parent.scxml'),out,O('stage129_parent'));p=out/'stage129_parent';c=out/'stage129_child';code=(p/'stage129_parent_machine.c').read_text();cm=(p/'CMakeLists.txt').read_text()
   self.assertIn('stage129_parent_invoke_event_map_0',code);self.assertIn('mapped.name_id=id',code);self.assertNotIn('target_sources(stage129_parent_machine PRIVATE ../stage129_child',cm);self.assertIn('target_link_libraries(stage129_parent_machine PUBLIC stage129_child_machine)',cm)
   r=Path(d)/'r.c';r.write_text('#include "stage129_parent_machine.h"\nint main(void){ESCX_StateMachine m;stage129_parent_Storage s;stage129_parent_Context c;ESCX_ProcessStatus x;c.user_context=0;c.condition=0;c.execute=0;x=stage129_parent_initialize(&m,&s,&c);if(x!=ESCX_STATUS_PROCESSED)return 1;x=ESCX_StateMachineStart(&m);if(x!=ESCX_STATUS_PROCESSED)return 2;x=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE129_PARENT_EVENT_PING,(void*)0);if(x!=ESCX_STATUS_PROCESSED)return 3;return ESCX_StateMachineGetFinalState(&m)==STAGE129_PARENT_STATE_PASS?0:4;}\n')
   src=[str(r),str(p/'stage129_parent_machine.c'),str(c/'stage129_child_machine.c')]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')];exe=Path(d)/'x';b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(p),'-I'+str(c)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);z=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,z.returncode,z.stderr)
 def test_multiple_invokes_same_owner_have_contiguous_map(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'one.scxml').write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="x"/></scxml>');(root/'two.scxml').write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="y"/></scxml>');parent=root/'parent.scxml';parent.write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="s"><invoke id="one" src="one.scxml"/><invoke id="two" src="two.scxml"/></state></scxml>');out=root/'g';get('c').emit(parse_file(parent),out,O('parent'));code=(out/'parent'/'parent_machine.c').read_text();self.assertIn('parent_invoke_first[2] = { 0, 0 }',code);self.assertIn('parent_invoke_count[2] = { 0, 2 }',code)
 def test_cycle_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a.scxml';b=Path(d)/'b.scxml';a.write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="a"><invoke id="b" src="b.scxml"/></state></scxml>');b.write_text('<scxml xmlns="http://www.w3.org/2005/07/scxml"><state id="b"><invoke id="a" src="a.scxml"/></state></scxml>')
   with self.assertRaisesRegex(ValueError,'ESCX2594'):get('c').emit(parse_file(a),Path(d)/'g',O('a'))
if __name__=='__main__':unittest.main()
