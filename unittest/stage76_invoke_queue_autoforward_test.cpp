#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	struct Data
	{
		int starts[4]; int start_count; int forwards[4]; int forward_count;
	};
	int Start(ESCX_StateMachine* m, void* storage, ESCX_InvokeToken)
	{
		Data* d = static_cast<Data*>(m->instance); d->starts[d->start_count++] = static_cast<int>(reinterpret_cast<size_t>(storage)); return ESCX_STATUS_PROCESSED;
	}
	int Forward(ESCX_StateMachine* m, void* storage, const ESCX_Event*)
	{
		Data* d = static_cast<Data*>(m->instance); d->forwards[d->forward_count++] = static_cast<int>(reinterpret_cast<size_t>(storage)); return ESCX_STATUS_PROCESSED;
	}
	const ESCX_StateDescriptor states[2] = { { 0 },{ 0,0,0,0,0,0,0,0,0,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN } };
	const ESCX_BYTE_T children[1] = { 0 }, plan_states[1] = { 0 }, owners[1] = { 0 };
	const ESCX_StatePlan plans[1] = { { 0,0 } }; const ESCX_Transition transitions[1] = { { ESCX_NO_PLAN,ESCX_NO_PLAN,0,ESCX_TRANSITION_TARGETLESS,0,0,0 } };
	const ESCX_SelectorFunction selectors[1] = { 0 }; const ESCX_UINT16_T bases[2] = { 0 }, slots[1] = { ESCX_NO_SELECTOR };
	const ESCX_StateMachineDefinition def = { states,children,transitions,plans,plan_states,selectors,bases,owners,slots,2,1,1,1,1,1,1,1,2 };
	void Init(ESCX_StateMachine* m, Data* d, ESCX_BYTE_T* active, ESCX_InvokeInstance* instances,
		ESCX_InvokeDescriptor* invokes, ESCX_BYTE_T count)
	{
		ESCX_StateMachineInit(m, &def, d, active, 1, 0, 0, 0);
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureInvokes(m, invokes, instances, count));
		static const ESCX_UINT16_T first[2] = { 0,0 }; static ESCX_BYTE_T counts[2]; counts[0] = 0; 
		counts[1] = count; static ESCX_InvokeMap map; map.state_first = first; 
		map.state_count = counts; map.state_count_total = 2; map.invoke_count_total = count;
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureInvokeMap(m, &map));
	}
}
TEST(Stage76InvokeWork, PendingFifoStartsOnlyScheduledDescriptorsInDocumentOrder)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {}; ESCX_InvokeInstance instances[3] = {};
	Data d = {};
	ESCX_InvokeDescriptor invokes[3] = 
	{ { 1,ESCX_NO_EVENT,ESCX_FALSE,reinterpret_cast<void*>(1),Start },{ 1,ESCX_NO_EVENT,ESCX_FALSE,reinterpret_cast<void*>(2),Start },{ 1,ESCX_NO_EVENT,ESCX_FALSE,reinterpret_cast<void*>(3),Start } };
	Init(&m, &d, active, instances, invokes, 3); 
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m));
	ASSERT_EQ(3, d.start_count); EXPECT_EQ(1, d.starts[0]);
	EXPECT_EQ(2, d.starts[1]); EXPECT_EQ(3, d.starts[2]); 
	EXPECT_EQ(0, m.pending_invoke_count); EXPECT_EQ(ESCX_NO_INVOKE, m.pending_invoke_head);
}
TEST(Stage76InvokeWork, AutoforwardVisitsOnlyActiveAutoforwardInvokes)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {}; 
	ESCX_InvokeInstance instances[3] = {}; Data d = {};
	ESCX_InvokeDescriptor invokes[3] =
	{ { 1,ESCX_NO_EVENT,ESCX_TRUE,reinterpret_cast<void*>(1),Start,0,0,0,0,0,0,Forward },{ 1,ESCX_NO_EVENT,ESCX_FALSE,reinterpret_cast<void*>(2),Start,0,0,0,0,0,0,Forward },{ 1,ESCX_NO_EVENT,ESCX_TRUE,reinterpret_cast<void*>(3),Start,0,0,0,0,0,0,Forward } };
	Init(&m, &d, active, instances, invokes, 3); 
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_EQ(2, m.active_autoforward_count);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineSend(&m, 1, 0)); 
	ASSERT_EQ(2, d.forward_count); EXPECT_EQ(1, d.forwards[0]);
	EXPECT_EQ(3, d.forwards[1]);
}
