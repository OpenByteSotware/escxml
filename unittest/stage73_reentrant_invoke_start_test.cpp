#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	struct Data
	{
		ESCX_InvokeToken token; int mode; int result; int starts; int finalizes;
	};
	int Finalize(ESCX_StateMachine* m, void*, const ESCX_Event*)
	{
		++static_cast<Data*>(m->instance)->finalizes; return ESCX_STATUS_PROCESSED;
	}
	int Start(ESCX_StateMachine* m, void*, ESCX_InvokeToken token)
	{
		Data* d = static_cast<Data*>(m->instance); d->token = token; ++d->starts;
		if (d->mode == 1)d->result = ESCX_StateMachineReceiveInvokeEvent(m, token, 1U, d);
		if (d->mode == 2)d->result = ESCX_StateMachineCompleteInvoke(m, token, d);
		if (d->mode == 3)return ESCX_STATUS_COMMUNICATION_ERROR;
		return ESCX_STATUS_PROCESSED;
	}
	const ESCX_StateDescriptor states[2] = { { 0 },{ 0,0,0,0,0,0,0,0,0,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN } };
	const ESCX_BYTE_T children[1] = { 0 }; 
	const ESCX_StatePlan plans[1] = { { 0,0 } }; 
	const ESCX_BYTE_T plan_states[1] = { 0 };
	const ESCX_Transition transitions[1] = { { ESCX_NO_PLAN,ESCX_NO_PLAN,0,ESCX_TRANSITION_TARGETLESS,0,0,0 } }; const ESCX_SelectorFunction selectors[1] = { 0 };
	const ESCX_UINT16_T bases[2] = { 0 }; 
	const ESCX_BYTE_T owners[1] = { 0 }; 
	const ESCX_UINT16_T slots[1] = { ESCX_NO_SELECTOR };
	const ESCX_StateMachineDefinition def = { states,children,transitions,plans,plan_states,selectors,bases,owners,slots,2,1,1,1,1,1,1,1,2 };
	void Init(ESCX_StateMachine* m, ESCX_BYTE_T* active, ESCX_InvokeInstance* instance, Data* data, ESCX_BYTE_T done)
	{
		static ESCX_InvokeDescriptor invoke; invoke = ESCX_InvokeDescriptor{ 1,done,ESCX_FALSE,0,Start,0,0,0,0,Finalize };
		ESCX_StateMachineInit(m, &def, data, active, 1, 0, 0, 0); ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureInvokes(m, &invoke, instance, 1));
	}
}
TEST(ReentrantInvokeStart, SynchronousChildEventUsesPublishedToken)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T a[1] = {}; 
	ESCX_InvokeInstance i[1] = {}; Data d = {}; d.mode = 1; 
	Init(&m, a, i, &d, ESCX_NO_EVENT); EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_EQ(ESCX_STATUS_PROCESSED, d.result); EXPECT_EQ(1, d.finalizes); EXPECT_TRUE(i[0].active);
}
TEST(ReentrantInvokeStart, SynchronousCompletionIsNotReactivated)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T a[1] = {}; 
	ESCX_InvokeInstance i[1] = {}; Data d = {}; d.mode = 2; 
	Init(&m, a, i, &d, ESCX_NO_EVENT); EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_EQ(ESCX_STATUS_PROCESSED, d.result); EXPECT_EQ(1, d.finalizes); EXPECT_FALSE(i[0].active);
	EXPECT_EQ(ESCX_STATUS_INVALID_ARGUMENT, ESCX_StateMachineReceiveInvokeEvent(&m, d.token, 1U, 0));
}
TEST(ReentrantInvokeStart, FailedStartInvalidatesTokenAndCanRestart)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T a[1] = {}; 
	ESCX_InvokeInstance i[1] = {}; Data d = {}; d.mode = 3; 
	Init(&m, a, i, &d, ESCX_NO_EVENT); 
	EXPECT_EQ(ESCX_STATUS_COMMUNICATION_ERROR, ESCX_StateMachineStart(&m)); 
	EXPECT_FALSE(i[0].active); EXPECT_EQ(ESCX_ERROR_COMMUNICATION, ESCX_StateMachineGetLastError(&m));
	EXPECT_EQ(ESCX_STATUS_INVALID_ARGUMENT, ESCX_StateMachineReceiveInvokeEvent(&m, d.token, 1U, 0)); 
	d.mode = 0; EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_TRUE(i[0].active); EXPECT_EQ(2, d.starts);
}
