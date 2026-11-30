#include <gtest/gtest.h>
extern "C" {
#include "StateMachine.h"
}
namespace
{
	const ESCX_StateDescriptor states[6] = {
	 { 0 },
	 { 0,0,0,0,0,0,2,0,0,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,3,1,1,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,2,0,0,0,2,2,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,1,0,0,5,1,3,ESCX_STATE_COMPOUND,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN },
	 { 0,0,0,4,0,0,0,2,4,ESCX_STATE_ATOMIC,ESCX_NO_SELECTOR,ESCX_NO_EVENT,ESCX_NO_HISTORY_SLOT,ESCX_NO_PLAN }
	};
	const ESCX_BYTE_T children[1] = { 0 };
	const ESCX_StatePlan plans[2] = { { 0,3 },{ 3,2 } };
	const ESCX_BYTE_T plan_states[5] = { 3,2,1,4,5 };
	const ESCX_SelectorFunction selectors[1] = { 0 };
	const ESCX_UINT16_T bases[6] = { 0 };
	const ESCX_BYTE_T owners[1] = { 0 };
	const ESCX_UINT16_T slots[1] = { ESCX_NO_SELECTOR };
	void Init(ESCX_StateMachine* m, ESCX_BYTE_T* active, ESCX_Transition* transition)
	{
		static ESCX_StateMachineDefinition def;
		def = ESCX_StateMachineDefinition{ states,children,transition,plans,plan_states,selectors,bases,owners,slots,6,1,1,2,5,1,1,1,2 };
		ESCX_StateMachineInit(m, &def, 0, active, 1, 0, 0, 0);
	}
}
TEST(TransitionNormalizationConformance, InternalFromAtomicSourceHasEffectiveExternalDomain)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {};
	ESCX_Transition transition = { 0,1,0,ESCX_TRANSITION_INTERNAL,3,2,0 };
	const ESCX_BYTE_T targets[1] = { 5 };
	const ESCX_TransitionDomainDescriptor descriptors[1] = { { 1,ESCX_TRANSITION_EXTERNAL,0,1 } };
	const ESCX_TransitionDomainMap map = { descriptors,targets,1,1 };
	Init(&m, active, &transition);
	EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureTransitionDomainMap(&m, &map));
}
TEST(TransitionNormalizationConformance, InternalWithTargetOutsideCompoundHasEffectiveExternalDomain)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {};
	ESCX_Transition transition = { 0,1,0,ESCX_TRANSITION_INTERNAL,2,1,0 };
	const ESCX_BYTE_T targets[1] = { 5 };
	const ESCX_TransitionDomainDescriptor descriptors[1] = { { 1,ESCX_TRANSITION_EXTERNAL,0,1 } };
	const ESCX_TransitionDomainMap map = { descriptors,targets,1,1 };
	Init(&m, active, &transition);
	EXPECT_EQ(ESCX_STATUS_PROCESSED, ESCX_StateMachineConfigureTransitionDomainMap(&m, &map));
}
TEST(TransitionNormalizationConformance, RejectsInternalEffectiveTypeForIneligibleDeclaration)
{
	ESCX_StateMachine m = {}; ESCX_BYTE_T active[1] = {};
	ESCX_Transition transition = { 0,1,0,ESCX_TRANSITION_INTERNAL,3,2,0 };
	const ESCX_BYTE_T targets[1] = { 5 };
	const ESCX_TransitionDomainDescriptor descriptors[1] = { { 3,ESCX_TRANSITION_INTERNAL,0,1 } };
	const ESCX_TransitionDomainMap map = { descriptors,targets,1,1 };
	Init(&m, active, &transition);
	EXPECT_EQ(ESCX_STATUS_INVALID_ARGUMENT, ESCX_StateMachineConfigureTransitionDomainMap(&m, &map));
}
