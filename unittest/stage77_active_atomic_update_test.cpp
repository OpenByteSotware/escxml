#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	int Select(ESCX_StateMachine*, void*, ESCX_UINT16_T* id)
	{
		*id = 0U; return ESCX_STATUS_PROCESSED;
	}
	const ESCX_StateDescriptor states[6] = {
	 { 0 },
	 { 0,0,0,0,0,3,ESCX_NO_STATE,0,0,ESCX_STATE_PARALLEL,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,1,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,2,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,3,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,4,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN }
	};
	const ESCX_BYTE_T children[3] = { 2,3,4 };
	const ESCX_StatePlan plans[2] = { { 0,1 },{ 1,1 } };
	const ESCX_BYTE_T plan_states[2] = { 2,5 };
	const ESCX_Transition transitions[1] = { { 0,1,0,ESCX_TRANSITION_EXTERNAL,2,1,0 } };
	const ESCX_SelectorFunction selectors[1] = { Select };
	const ESCX_UINT16_T bases[6] = { 0,0,0,0,0,0 };
	const ESCX_BYTE_T owners[2] = { 0,2 };
	const ESCX_UINT16_T slots[2] = { ESCX_NO_SELECTOR,0 };
	const ESCX_StateMachineDefinition def = { states,children,transitions,plans,plan_states,selectors,bases,owners,slots,6,3,1,2,2,1,2,1,2 };
	void ExpectPositionMap(const ESCX_StateMachine& m)
	{
		for (ESCX_BYTE_T i = 0U; i < m.active_atomic_count; ++i) {
			ASSERT_NE(ESCX_NO_STATE, m.active_atomic_states[i]);
			EXPECT_EQ(i, m.active_atomic_position[m.active_atomic_states[i]]);
		}
	}
}
TEST(Stage77ActiveAtomicUpdates, RemovalSwapsLastLeafAndMaintainsDirectPositions)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {};
	ESCX_StateMachineInit(&m, &def, 0, active, 1, 0, 0, 0);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m));
	ASSERT_EQ(3, m.active_atomic_count); ExpectPositionMap(m);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineSend(&m, 1, 0));
	ASSERT_EQ(3, m.active_atomic_count);
	EXPECT_EQ(ESCX_NO_ATOMIC_POSITION, m.active_atomic_position[2]);
	EXPECT_NE(ESCX_NO_ATOMIC_POSITION, m.active_atomic_position[3]);
	EXPECT_NE(ESCX_NO_ATOMIC_POSITION, m.active_atomic_position[4]);
	EXPECT_NE(ESCX_NO_ATOMIC_POSITION, m.active_atomic_position[5]);
	ExpectPositionMap(m);
}
TEST(Stage77ActiveAtomicUpdates, StopAndRestartResetListAndPositionMap)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {};
	ESCX_StateMachineInit(&m, &def, 0, active, 1, 0, 0, 0);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m));
	ESCX_StateMachineStop(&m);
	EXPECT_EQ(0, m.active_atomic_count);
	for (ESCX_UINT16_T state = 0U; state < ESCX_MAX_STATES; ++state) EXPECT_EQ(ESCX_NO_ATOMIC_POSITION, m.active_atomic_position[state]);
	ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&m));
	ASSERT_EQ(3, m.active_atomic_count); ExpectPositionMap(m);
}
