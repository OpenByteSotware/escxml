#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	const ESCX_StateDescriptor states[10] = {
	 { 0 },
	 { 0,0,0,0,0,2,2,0,0,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,1,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,0,1,2,ESCX_STATE_HISTORY_DEEP,ESCX_NO_SELECTOR,ESCX_NO_EVENT,0,0 },
	 { 0 },{ 0 },{ 0 },{ 0 },{ 0 },{ 0 }
	};
	const ESCX_BYTE_T children[2] = { 2,3 };
	const ESCX_Transition transitions[1] = { { ESCX_NO_PLAN,ESCX_NO_PLAN,0,ESCX_TRANSITION_TARGETLESS,0,0,0 } };
	const ESCX_StatePlan plans[1] = { { 0,1 } }; const ESCX_BYTE_T plan_states[1] = { 2 };
	const ESCX_SelectorFunction selectors[1] = { 0 }; const ESCX_UINT16_T bases[10] = { 0 };
	const ESCX_BYTE_T owners[1] = { 0 }; const ESCX_UINT16_T slots[1] = { ESCX_NO_SELECTOR };
	const ESCX_StateMachineDefinition def = { states,children,transitions,plans,plan_states,selectors,bases,owners,slots,10,2,1,1,1,1,1,1,2 };
}
TEST(Stage79CompactHistoryStorage, GeneratedSingleStateSlotNeedsOneByteNotWholeMachineBitmap)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[2] = {}, valid[1] = {}, history_bits[1] = {};
	ESCX_HistoryStorage history = { valid,history_bits,1,1 };
	const ESCX_UINT16_T first[1] = { 0 }; const ESCX_BYTE_T count[1] = { 1 }; 
	const ESCX_BYTE_T mapped[1] = { 2 };
	const ESCX_HistoryMap map = { first,count,mapped,1,1 };
	ESCX_StateMachineInit(&m, &def, 0, active, 2, &history, 0, 0);
	EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureHistoryMap(&m, &map));
	EXPECT_EQ(&map, m.history_map);
}
TEST(Stage79CompactHistoryStorage, RejectsGeneratedSlotWhoseLocalBitmapExceedsStride)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[2] = {}, valid[1] = {}, history_bits[1] = {};
	ESCX_HistoryStorage history = { valid,history_bits,1,1 };
	const ESCX_UINT16_T first[1] = { 0 };
	const ESCX_BYTE_T count[1] = { 9 };
	const ESCX_BYTE_T mapped[9] = { 2,2,2,2,2,2,2,2,2 };
	const ESCX_HistoryMap map = { first,count,mapped,9,1 };
	ESCX_StateMachineInit(&m, &def, 0, active, 2, &history, 0, 0);
	EXPECT_EQ(ESCX_STATUS_INVALID_ARGUMENT, ESCX_StateMachineConfigureHistoryMap(&m, &map));
	EXPECT_EQ(nullptr, m.history_map);
}
