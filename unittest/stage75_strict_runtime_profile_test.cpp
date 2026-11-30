#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	const ESCX_StateDescriptor states[2] =
	{
		{ 0 },
		{ 0,0,0,0,0,0,0,0,0,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN }
	};
	const ESCX_BYTE_T children[1] = { 0 };
	const ESCX_StatePlan plans[1] = { { 0,0 } };
	const ESCX_BYTE_T plan_states[1] = { 0 };
	const ESCX_Transition transitions[1] =
	{
		{ ESCX_NO_PLAN,ESCX_NO_PLAN,0,ESCX_TRANSITION_TARGETLESS,ESCX_NO_STATE,0,0 }
	};
	const ESCX_SelectorFunction selectors[1] = { 0 };
	const ESCX_UINT16_T bases[2] = { 0,0 };
	const ESCX_BYTE_T owners[1] = { 0 };
	const ESCX_UINT16_T slots[1] = { ESCX_NO_SELECTOR };
	const ESCX_StateMachineDefinition definition =
	{
		states,children,transitions,plans,plan_states,selectors,
		bases,owners,slots,2,1,1,1,1,1,1,1,2
	};
	const ESCX_UINT16_T fast_bases[2] = { 0,0 };
	const ESCX_BYTE_T fast_owners[1] = { 0 };
	const ESCX_UINT16_T fast_slots[1] = { ESCX_NO_SELECTOR };
	const ESCX_UINT16_T eventless[2] = { ESCX_NO_SELECTOR,ESCX_NO_SELECTOR };
	const ESCX_FastDispatch fast =
	{
		fast_bases,fast_owners,fast_slots,1,eventless,2
	};
	const ESCX_BYTE_T conflict_bits[1] = { 0x01U };
	const ESCX_ConflictMap conflicts = { conflict_bits,1,1 };
	const ESCX_BYTE_T preemption_bits[1] = { 0x00U };
	const ESCX_PreemptionMap preemption = { preemption_bits,1,1 };
	const ESCX_TransitionDomainDescriptor domains[1] =
	{
		{ ESCX_NO_STATE,ESCX_TRANSITION_TARGETLESS,0,0 }
	};
	const ESCX_BYTE_T targets[1] = { 0 };
	const ESCX_TransitionDomainMap domain_map = { domains,targets,1,0 };
	const ESCX_BYTE_T exit_states[1] = { 1 };
	const ESCX_ExitOrder exit_order = { exit_states,1 };
	void ConfigureRequiredMetadata(ESCX_StateMachine* machine, ESCX_MicrostepWorkspace* workspace)
	{
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureFastDispatch(machine, &fast));
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureConflictMap(machine, &conflicts));
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigurePreemptionMap(machine, &preemption));
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureTransitionDomainMap(machine, &domain_map));
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureWorkspace(machine, workspace));
		ASSERT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureExitOrder(machine, &exit_order));
	}
}
TEST(StrictRuntimeProfile, RejectsStartWhenGeneratedMetadataIsMissing)
{
	ESCX_StateMachine machine = {};
	ESCX_BYTE_T active[1] = {};
	ESCX_StateMachineInit(&machine, &definition, 0, active, 1, 0, 0, 0);
	ASSERT_EQ(ESCX_STATUS_PROCESSED,
		ESCX_StateMachineConfigureRuntimeProfile(&machine, ESCX_RUNTIME_PROFILE_STRICT_O1));
	EXPECT_EQ(ESCX_STATUS_STRICT_METADATA_REQUIRED, ESCX_StateMachineStart(&machine));
	EXPECT_FALSE(ESCX_StateMachineIsRunning(&machine));
}
TEST(StrictRuntimeProfile, StartsWhenRequiredGeneratedMetadataIsInstalled)
{
	ESCX_StateMachine machine = {};
	ESCX_BYTE_T active[1] = {};
	ESCX_BYTE_T exit_buffer[1] = {}, entry_buffer[1] = {};
	ESCX_BYTE_T exit_seen[1] = {}, entry_seen[1] = {};
	ESCX_MicrostepWorkspace workspace =
	{
		exit_buffer,1,0,entry_buffer,1,0,exit_seen,entry_seen,1
	};
	ESCX_StateMachineInit(&machine, &definition, 0, active, 1, 0, 0, 0);
	ConfigureRequiredMetadata(&machine, &workspace);
	ASSERT_EQ(ESCX_STATUS_PROCESSED,
		ESCX_StateMachineConfigureRuntimeProfile(&machine, ESCX_RUNTIME_PROFILE_STRICT_O1));
	EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&machine));
	EXPECT_TRUE(ESCX_StateMachineIsRunning(&machine));
}
TEST(StrictRuntimeProfile, CompatibilityRemainsDefault)
{
	ESCX_StateMachine machine = {};
	ESCX_BYTE_T active[1] = {};
	ESCX_StateMachineInit(&machine, &definition, 0, active, 1, 0, 0, 0);
	EXPECT_EQ(ESCX_RUNTIME_PROFILE_COMPATIBILITY, machine.runtime_profile);
	EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineStart(&machine));
	EXPECT_EQ(ESCX_STATUS_INVALID_ARGUMENT,
		ESCX_StateMachineConfigureRuntimeProfile(&machine, ESCX_RUNTIME_PROFILE_STRICT_O1));
}
