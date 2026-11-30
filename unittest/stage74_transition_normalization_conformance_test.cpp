#include <gtest/gtest.h>

extern "C" {
#include "StateMachine.h"
}

namespace
{
    const ESCX_StateDescriptor states[6] = {
        { 0 },
        {
            0, 0, 0, 0, 0, 0, 2, 0, 0,
            ESCX_STATE_COMPOUND,
            ESCX_NO_SELECTOR,
            ESCX_NO_EVENT,
            ESCX_NO_HISTORY_SLOT,
            ESCX_NO_PLAN
        },
        {
            0, 0, 0, 1, 0, 0, 3, 1, 1,
            ESCX_STATE_COMPOUND,
            ESCX_NO_SELECTOR,
            ESCX_NO_EVENT,
            ESCX_NO_HISTORY_SLOT,
            ESCX_NO_PLAN
        },
        {
            0, 0, 0, 2, 0, 0, 0, 2, 2,
            ESCX_STATE_ATOMIC,
            ESCX_NO_SELECTOR,
            ESCX_NO_EVENT,
            ESCX_NO_HISTORY_SLOT,
            ESCX_NO_PLAN
        },
        {
            0, 0, 0, 1, 0, 0, 5, 1, 3,
            ESCX_STATE_COMPOUND,
            ESCX_NO_SELECTOR,
            ESCX_NO_EVENT,
            ESCX_NO_HISTORY_SLOT,
            ESCX_NO_PLAN
        },
        {
            0, 0, 0, 4, 0, 0, 0, 2, 4,
            ESCX_STATE_ATOMIC,
            ESCX_NO_SELECTOR,
            ESCX_NO_EVENT,
            ESCX_NO_HISTORY_SLOT,
            ESCX_NO_PLAN
        }
    };

    const ESCX_BYTE_T children[1] = { 0 };

    /*
     * Plan 0 is the exit plan for a transition from the state-2
     * subtree to the state-4 subtree. State 1 is the transition
     * domain and therefore must not be included in the exit plan.
     *
     * Plan 0: exit states 3, 2
     * Plan 1: enter states 4, 5
     */
    const ESCX_StatePlan plans[2] = {
        { 0, 2 },
        { 2, 2 }
    };

    const ESCX_BYTE_T plan_states[4] = {
        3, 2,
        4, 5
    };

    const ESCX_SelectorFunction selectors[1] = { 0 };
    const ESCX_UINT16_T bases[6] = { 0 };
    const ESCX_BYTE_T owners[1] = { 0 };
    const ESCX_UINT16_T slots[1] = { ESCX_NO_SELECTOR };

    void Init(
        ESCX_StateMachine* machine,
        ESCX_BYTE_T* active,
        ESCX_Transition* transition)
    {
        static ESCX_StateMachineDefinition definition;

        definition = ESCX_StateMachineDefinition{
            states,
            children,
            transition,
            plans,
            plan_states,
            selectors,
            bases,
            owners,
            slots,
            6,  /* state_count */
            1,  /* child_count */
            1,  /* transition_count */
            2,  /* plan_count */
            4,  /* plan_state_count */
            1,  /* selector_count */
            1,  /* dispatch_slot_count */
            1,  /* initial_state */
            2   /* event_count */
        };

        ESCX_StateMachineInit(
            machine,
            &definition,
            0,
            active,
            1,
            0,
            0,
            0);
    }
}

TEST(
    TransitionNormalizationConformance,
    InternalFromAtomicSourceHasEffectiveExternalDomain)
{
    ESCX_StateMachine machine = {};
    ESCX_BYTE_T active[1] = {};

    ESCX_Transition transition = {
        0,
        1,
        0,
        ESCX_TRANSITION_INTERNAL,
        3,
        2,
        0
    };

    const ESCX_BYTE_T targets[1] = { 5 };

    const ESCX_TransitionDomainDescriptor descriptors[1] = {
        {
            1,
            ESCX_TRANSITION_EXTERNAL,
            0,
            1
        }
    };

    const ESCX_TransitionDomainMap map = {
        descriptors,
        targets,
        1,
        1
    };

    Init(&machine, active, &transition);

    EXPECT_EQ(
        ESCX_STATUS_PROCESSED,
        ESCX_StateMachineConfigureTransitionDomainMap(
            &machine,
            &map));
}

TEST(
    TransitionNormalizationConformance,
    InternalWithTargetOutsideCompoundHasEffectiveExternalDomain)
{
    ESCX_StateMachine machine = {};
    ESCX_BYTE_T active[1] = {};

    ESCX_Transition transition = {
        0,
        1,
        0,
        ESCX_TRANSITION_INTERNAL,
        2,
        1,
        0
    };

    const ESCX_BYTE_T targets[1] = { 5 };

    const ESCX_TransitionDomainDescriptor descriptors[1] = {
        {
            1,
            ESCX_TRANSITION_EXTERNAL,
            0,
            1
        }
    };

    const ESCX_TransitionDomainMap map = {
        descriptors,
        targets,
        1,
        1
    };

    Init(&machine, active, &transition);

    EXPECT_EQ(
        ESCX_STATUS_PROCESSED,
        ESCX_StateMachineConfigureTransitionDomainMap(
            &machine,
            &map));
}

TEST(
    TransitionNormalizationConformance,
    RejectsInternalEffectiveTypeForIneligibleDeclaration)
{
    ESCX_StateMachine machine = {};
    ESCX_BYTE_T active[1] = {};

    ESCX_Transition transition = {
        0,
        1,
        0,
        ESCX_TRANSITION_INTERNAL,
        3,
        2,
        0
    };

    const ESCX_BYTE_T targets[1] = { 5 };

    const ESCX_TransitionDomainDescriptor descriptors[1] = {
        {
            3,
            ESCX_TRANSITION_INTERNAL,
            0,
            1
        }
    };

    const ESCX_TransitionDomainMap map = {
        descriptors,
        targets,
        1,
        1
    };

    Init(&machine, active, &transition);

    EXPECT_EQ(
        ESCX_STATUS_INVALID_ARGUMENT,
        ESCX_StateMachineConfigureTransitionDomainMap(
            &machine,
            &map));
}