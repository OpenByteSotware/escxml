import csv,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from escxml import parse_file
from escxml.backends.registry import get
class Options:
 def __init__(self,name):self.name=name
class Stage127Tests(unittest.TestCase):
 def build(self,fixture,name,runner_text,defines=()):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'generated';get('c').emit(parse_file(fixture),out,Options(name));g=out/fixture.stem
   runner=Path(d)/'runner.c';runner.write_text(runner_text,encoding='ascii');exe=Path(d)/'run'
   src=[str(runner),str(g/(name+'_machine.c'))]+[str(ROOT.parent/'src'/x) for x in ('StateMachine.c','StateMachineEventQueue.c','AssertHandler.c')]
   cmd=['gcc','-std=c90','-Wall','-Wextra','-Wpedantic']+list(defines)+['-I'+str(ROOT.parent/'include'),'-I'+str(g)]+src+['-lm','-o',str(exe)]
   b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(0,b.returncode,b.stderr)
   r=subprocess.run([str(exe)],capture_output=True,text=True);self.assertEqual(0,r.returncode,r.stderr)
   return (g/(name+'_machine.c')).read_text(encoding='ascii')
 def test_error_event_internal_fifo_and_normal_processing_401_402_421(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  runner='''#include "stage127_w3c_error_queue_machine.h"
static int execute(ESCX_StateMachine* m,ESCX_UINT16_T id,void* u){ESCX_ProcessStatus r;(void)id;(void)u;r=ESCX_StateMachineSend(m,(ESCX_BYTE_T)STAGE127_W3C_ERROR_QUEUE_EVENT_EXTERNAL_LATER,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return (int)r;return (int)ESCX_STATUS_CALLBACK_FAILED;}
int main(void){ESCX_StateMachine m;stage127_w3c_error_queue_Storage s;stage127_w3c_error_queue_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=execute;r=stage127_w3c_error_queue_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;if(c.data[STAGE127_W3C_ERROR_QUEUE_DATA_RESULT]!=12.0)return 3;if(ESCX_StateMachineIsInState(&m,(ESCX_BYTE_T)STAGE127_W3C_ERROR_QUEUE_STATE_AFTERERROR)==ESCX_FALSE)return 4;if(m.internal_queue.count!=0U||m.external_queue.count!=1U)return 5;if(ESCX_StateMachineGetLastError(&m)!=ESCX_ERROR_EXECUTION)return 6;r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE127_W3C_ERROR_QUEUE_EVENT_QUEUED_FIRST,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 7;if(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)STAGE127_W3C_ERROR_QUEUE_STATE_PASS)return 8;return 0;}
'''
  code=self.build(ROOT/'tests/fixtures/stage127_w3c_error_queue.scxml','stage127_w3c_error_queue',runner)
  self.assertIn('ESCX_StateMachineConfigureErrorEvents',code);self.assertIn('ESCX_EVENT_TYPE_PLATFORM',code);self.assertIn('ESCX_EVENT_ORIGIN_PLATFORM',code)
 def test_invoke_start_precedes_processing_queued_external_423(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  runner='''#include "stage127_w3c_invoke_external_order_machine.h"
static int started=0;
static int start_invoke(ESCX_StateMachine* m,void* storage,ESCX_InvokeToken token){ESCX_ProcessStatus r;(void)storage;(void)token;started=1;r=ESCX_StateMachineSend(m,(ESCX_BYTE_T)STAGE127_W3C_INVOKE_EXTERNAL_ORDER_EVENT_INVOKE_EXTERNAL,(void*)0);return (int)r;}
int main(void){ESCX_StateMachine m;stage127_w3c_invoke_external_order_Storage s;stage127_w3c_invoke_external_order_Context c;ESCX_InvokeInstance instance[1];ESCX_InvokeDescriptor descriptor[1];ESCX_UINT16_T first[4]={0U,0U,1U,1U};ESCX_BYTE_T count[4]={0U,1U,0U,0U};ESCX_InvokeMap map={first,count,4U,1U};ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=0;r=stage127_w3c_invoke_external_order_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;descriptor[0].owner_state=(ESCX_BYTE_T)STAGE127_W3C_INVOKE_EXTERNAL_ORDER_STATE_WAITING;descriptor[0].done_event=ESCX_NO_EVENT;descriptor[0].autoforward=ESCX_FALSE;descriptor[0].child_storage=0;descriptor[0].start=start_invoke;descriptor[0].cancel=0;descriptor[0].forward=0;descriptor[0].finalize=0;descriptor[0].done_data=0;descriptor[0].finalize_status=0;descriptor[0].initialize=0;descriptor[0].forward_event=0;r=ESCX_StateMachineConfigureInvokes(&m,descriptor,instance,1U);if(r!=ESCX_STATUS_PROCESSED)return 2;r=ESCX_StateMachineConfigureInvokeMap(&m,&map);if(r!=ESCX_STATUS_PROCESSED)return 3;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 4;if(!started||instance[0].active==ESCX_FALSE)return 5;if(m.external_queue.count!=1U)return 6;if(ESCX_StateMachineIsInState(&m,(ESCX_BYTE_T)STAGE127_W3C_INVOKE_EXTERNAL_ORDER_STATE_WAITING)==ESCX_FALSE)return 7;r=ESCX_StateMachineSend(&m,(ESCX_BYTE_T)STAGE127_W3C_INVOKE_EXTERNAL_ORDER_EVENT_KICK,(void*)0);if(r!=ESCX_STATUS_PROCESSED)return 8;if(ESCX_StateMachineGetFinalState(&m)!=(ESCX_BYTE_T)STAGE127_W3C_INVOKE_EXTERNAL_ORDER_STATE_PASS)return 9;return 0;}
'''
  code=self.build(ROOT/'tests/fixtures/stage127_w3c_invoke_external_order.scxml','stage127_w3c_invoke_external_order',runner)
  self.assertIn('ESCX_RUNTIME_PROFILE_STRICT_O1',code)
 def test_small_queue_build_preserves_semantics(self):
  if not shutil.which('gcc'):self.skipTest('gcc unavailable')
  runner='''#include "stage127_w3c_error_queue_machine.h"
static int execute(ESCX_StateMachine* m,ESCX_UINT16_T id,void* u){(void)m;(void)id;(void)u;return (int)ESCX_STATUS_CALLBACK_FAILED;}
int main(void){ESCX_StateMachine m;stage127_w3c_error_queue_Storage s;stage127_w3c_error_queue_Context c;ESCX_ProcessStatus r;c.user_context=0;c.condition=0;c.execute=execute;r=stage127_w3c_error_queue_initialize(&m,&s,&c);if(r!=ESCX_STATUS_PROCESSED)return 1;r=ESCX_StateMachineStart(&m);if(r!=ESCX_STATUS_PROCESSED)return 2;return c.data[STAGE127_W3C_ERROR_QUEUE_DATA_RESULT]==12.0?0:3;}
'''
  self.build(ROOT/'tests/fixtures/stage127_w3c_error_queue.scxml','stage127_w3c_error_queue',runner,('-DESCX_QUEUE_SIZE=2U',))
 def test_manifest_tracks_queue_cluster(self):
  with (ROOT.parent/'conformance/W3C_IRP_MANIFEST.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  for assertion in ('401','402','421','423'):
   row=next(r for r in rows if r['assertion_id']==assertion);self.assertIn(row['disposition'],('MAPPED','PASS-ADAPTED'));self.assertTrue('test_stage127.py' in row['evidence'] or 'test_stage142.py' in row['evidence'])
if __name__=='__main__':unittest.main()
