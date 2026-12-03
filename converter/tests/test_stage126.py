import csv,re,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.analyze import analyze
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class Stage126Tests(unittest.TestCase):
 def generate_build_run(self,fixture,name,runner):
  out=Path(runner.parent)/'generated';get('c').emit(parse_file(fixture),out,Options(name));g=out/fixture.stem
  runner.write_text('#include "%s_machine.h"\nint main(void){ESCX_StateMachine m;%s_Storage s;%s_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=%s_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;%sif(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)%s_STATE_PASS)return 4;return 0;}\n'%(name,name,name,name,('r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)%s_EVENT_GO,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 3;'%name.upper()) if 'eventless' not in name else '',name.upper()),encoding='ascii')
  exe=runner.parent/'run';src=[str(runner),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
  b=subprocess.run(['gcc','-std=c90','-Wall','-Wextra','-Wpedantic','-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)],capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr);r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr);return g
 def test_optimal_set_descendant_preemption_and_parallel_nonconflict_403(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  fixture=ROOT/'tests/fixtures/stage126_w3c_optimal_set.scxml';a=analyze(parse_file(fixture));ancestor=next(t for t in a.transitions if a.states[t.source_index].id=='p' and t.events==['go']);left=next(t for t in a.transitions if a.states[t.source_index].id=='leftA');right=next(t for t in a.transitions if a.states[t.source_index].id=='rightA')
  self.assertIn(ancestor.index,a.conflict_rows[left.index]);self.assertNotIn(right.index,a.conflict_rows[left.index])
  with tempfile.TemporaryDirectory() as d:
   g=self.generate_build_run(fixture,'stage126_w3c_optimal_set',Path(d)/'runner.c');code=(g/'stage126_w3c_optimal_set_machine.c').read_text();self.assertIn('stage126_w3c_optimal_set_conflict_bits',code);self.assertIn('stage126_w3c_optimal_set_preemption_bits',code)
 def test_exit_content_entry_activation_order_404_405_406_411(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:
   g=self.generate_build_run(ROOT/'tests/fixtures/stage126_w3c_microstep_order.scxml','stage126_w3c_microstep_order',Path(d)/'runner.c');code=(g/'stage126_w3c_microstep_order_machine.c').read_text();self.assertLess(code.index('+ 4.0'),code.index('+ 5.0'));self.assertIn('ESCX_StateMachineIsInState',code);header=(g/'stage126_w3c_microstep_order_machine.h').read_text();self.assertIn('exit_buffer[9]',header);self.assertIn('entry_buffer[9]',header)
 def test_optimal_eventless_set_precedes_internal_queue_419(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  with tempfile.TemporaryDirectory() as d:self.generate_build_run(ROOT/'tests/fixtures/stage126_w3c_eventless_first.scxml','stage126_w3c_eventless_first',Path(d)/'runner.c')
 def test_manifest_tracks_stage126_cluster(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  for assertion in ('403','404','405','406','411','419'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertTrue(row['disposition'].startswith('PASS'));self.assertIn('conformance/w3c/official',row['evidence'])
if __name__=='__main__':unittest.main()
