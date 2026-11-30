#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	struct Data
	{
		int done_actions; ESCX_BYTE_T completed_regions; ESCX_BOOL_T parallel_ready;
	};
	void ObserveDone(ESCX_StateMachine* m, void*)
	{
		Data* d = static_cast<Data*>(m->instance); ++d->done_actions; d->completed_regions = m->completion_child_count[2]; d->parallel_ready = m->completion_ready[2];
	}
	int SelectDone(ESCX_StateMachine*, void*, ESCX_UINT16_T* id)
	{
		*id = 0U; return ESCX_STATUS_PROCESSED;
	}
	const ESCX_StateDescriptor states[7] = 
	{ { 0 },{ 0,0,0,0,0,1,2,0,0,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },{ 0,0,0,1,1,2,ESCX_NO_STATE,1,1,ESCX_STATE_PARALLEL,ESCX_NO_SELECTOR,1,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },{ 0,0,0,2,0,0,4,2,2,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },{ 0,0,0,3,0,0,0,3,3,ESCX_STATE_FINAL,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },{ 0,0,0,2,0,0,6,2,4,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },{ 0,0,0,5,0,0,0,3,5,ESCX_STATE_FINAL,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN } };
	const ESCX_BYTE_T children[3] = { 2,3,5 }; 
	const ESCX_StatePlan plans[1] = { { 0,0 } }; 
	const ESCX_BYTE_T plan_states[1] = { 0 };
	const ESCX_Transition transitions[1] = 
	{ { ESCX_NO_PLAN,ESCX_NO_PLAN,ObserveDone,ESCX_TRANSITION_TARGETLESS,1,0,0 } }; 
	const ESCX_SelectorFunction selectors[1] = { SelectDone }; const ESCX_UINT16_T bases[7] = { 0 }; 
	const ESCX_BYTE_T owners[2] = { 0,1 }; 
	const ESCX_UINT16_T slots[2] = { ESCX_NO_SELECTOR,0 };
	const ESCX_StateMachineDefinition def = 
	{ states,children,transitions,plans,plan_states,selectors,bases,owners,slots,7,3,1,1,1,1,2,1,2 };
}
TEST(Stage78CompletionDetection, ParallelCompletionUsesIncrementalRegionCounts)
{
	ESCX_StateMachine m = {}; 
	ESCX_BYTE_T active[1] = {}, completion[1] = {};
	Data d = {}; 
	ESCX_StateMachineInit(&m, &def, &d, active, 1, 0, 0, 0);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureCompletionStorage(&m, completion, 1));
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_EQ(2, m.completion_child_required[2]); 
	EXPECT_EQ(2, m.completion_child_count[2]);
	EXPECT_TRUE(m.completion_ready[3]); 
	EXPECT_TRUE(m.completion_ready[5]); 
	EXPECT_TRUE(m.completion_ready[2]); 
	EXPECT_EQ(1, d.done_actions); 
	EXPECT_EQ(2, d.completed_regions); EXPECT_TRUE(d.parallel_ready); 
	EXPECT_TRUE(ESCX_StateMachineIsRunning(&m));
}
TEST(Stage78CompletionDetection, StopAndRestartResetAndRebuildCompletionTracking)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {}, completion[1] = {}; Data d = {}; 
	ESCX_StateMachineInit(&m, &def, &d, active, 1, 0, 0, 0);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureCompletionStorage(&m, completion, 1)); 
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	ESCX_StateMachineStop(&m); 
	EXPECT_EQ(0, m.completion_child_count[2]); 
	EXPECT_FALSE(m.completion_ready[2]); 
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m)); 
	EXPECT_EQ(2, m.completion_child_count[2]); 
	EXPECT_TRUE(m.completion_ready[2]); 
	EXPECT_EQ(2, d.done_actions);
}
