W3C SCXML 1.0 Mandatory Conformance Tests

Plain-English requirements synopsis | ESCXML reference

168 individual mandatory test cases from the W3C SCXML 1.0 Implementation Report assertion table. Optional assertions are excluded. The three Test403 variants are documented separately. Manual-verification mandatory cases are included.
# How to use this reference
Each entry explains the behavior checked by the W3C assertion, its implementation significance, and the ESCXML area most likely involved. These are concise interpretations, not copies of the normative text. A mandatory classification does not mean an optional datamodel or optional BasicHTTP transport must be implemented: conditional assertions apply only when their prerequisite feature is supported.

Expected result: the processor demonstrates the described behavior and the corresponding test reports success. Some W3C fixtures require human observation rather than an automatic pass/fail final state.
# Mandatory test index
Section 3.2 - Initial configuration (2): Test355, Test576

Section 3.3 - Compound states (1): Test364

Section 3.7 - Final states and completion (2): Test372, Test570

Section 3.8 - State entry (2): Test375, Test376

Section 3.9 - State exit (2): Test377, Test378

Section 3.10 - History (4): Test387, Test579, Test580, Test388

Section 3.12 - Event matching and errors (4): Test396, Test399, Test401, Test402

Section 3.13 - Interpreter algorithm and transitions (23): Test403a, Test403b, Test403c, Test404, Test405, Test406, Test407, Test409, Test411, Test412, Test413, Test415, Test416, Test417, Test419, Test421, Test422, Test423, Test503, Test504, Test505, Test506, Test533

Section 4.2 - Raise (1): Test144

Section 4.3 - Conditional executable content (3): Test147, Test148, Test149

Section 4.6 - Foreach (7): Test150, Test151, Test152, Test153, Test155, Test156, Test525

Section 4.9 - Executable blocks (2): Test158, Test159

Section 5.3 - Data initialization and binding (7): Test276, Test277, Test279, Test280, Test550, Test551, Test552

Section 5.4 - Assignment (3): Test286, Test287, Test487

Section 5.5 - Completion data (1): Test294

Section 5.6 - Content (3): Test527, Test528, Test529

Section 5.7 - Parameters (3): Test298, Test343, Test488

Section 5.8 - Scripts (4): Test301, Test302, Test303, Test304

Section 5.9 - Expressions (8): Test307, Test309, Test310, Test311, Test312, Test313, Test314, Test344

Section 5.10 - System variables and event fields (20): Test318, Test319, Test321, Test322, Test323, Test324, Test325, Test326, Test329, Test330, Test331, Test332, Test333, Test335, Test336, Test337, Test338, Test339, Test342, Test346

Section 6.2 - Sending events (18): Test172, Test173, Test174, Test175, Test176, Test178, Test179, Test183, Test185, Test186, Test187, Test194, Test198, Test199, Test200, Test205, Test521, Test553

Section 6.3 - Canceling delayed sends (3): Test207, Test208, Test210

Section 6.4 - Invocation (29): Test215, Test216, Test220, Test223, Test224, Test225, Test226, Test228, Test229, Test230, Test232, Test233, Test234, Test235, Test236, Test237, Test239, Test240, Test241, Test242, Test243, Test244, Test245, Test247, Test250, Test252, Test253, Test530, Test554

Section B.1 - Null datamodel (1): Test436

Section C.1 - SCXML Event I/O Processor (15): Test189, Test190, Test191, Test192, Test347, Test348, Test349, Test350, Test351, Test352, Test354, Test495, Test496, Test500, Test501
# 3.2  Initial configuration
## Test 355
**What it validates.** Select the first child state in document order when the root has no initial attribute.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 355, specification section 3.2.
## Test 576
**What it validates.** Enter the root states named by its explicit initial attribute.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 576, specification section 3.2.
# 3.3  Compound states
## Test 364
**What it validates.** Enter a compound state's default initial child after entering the parent; use initial declarations or its first child.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 364, specification section 3.3.
# 3.7  Final states and completion
## Test 372
**What it validates.** Generate done.state.<parent> after entering a final child and completing its onentry actions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 372, specification section 3.7.
## Test 570
**What it validates.** Generate parallel completion after all regions have reached final states, following child completion.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 570, specification section 3.7.
# 3.8  State entry
## Test 375
**What it validates.** Execute multiple onentry handlers in document order.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 375, specification section 3.8.
## Test 376
**What it validates.** Treat each onentry handler as its own executable-content block.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 376, specification section 3.8.
# 3.9  State exit
## Test 377
**What it validates.** Execute multiple onexit handlers in document order.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 377, specification section 3.9.
## Test 378
**What it validates.** Treat each onexit handler as its own executable-content block.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 378, specification section 3.9.
# 3.10  History
## Test 387
**What it validates.** Use default history targets if a history state is targeted before its parent has ever been visited.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 387, specification section 3.10.
## Test 579
**What it validates.** On first-visit history entry, execute default history-transition content after parent onentry and possible initial-transition content.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 579, specification section 3.10.
## Test 580
**What it validates.** Never include a history pseudostate itself in the active state configuration.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 580, specification section 3.10.
## Test 388
**What it validates.** Restore the recorded state configuration when history is targeted after its parent was visited.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 388, specification section 3.10.
# 3.12  Event matching and errors
## Test 396
**What it validates.** Use the event name exposed through _event when matching transition event descriptors.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 396, specification section 3.12.
## Test 399
**What it validates.** Match event descriptors by case-sensitive exact token match or dot-token prefix.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 399, specification section 3.12.
## Test 401
**What it validates.** Enqueue platform-generated error events on the internal event queue.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 401, specification section 3.12.
## Test 402
**What it validates.** Process queued error events with ordinary event-processing semantics.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 402, specification section 3.12.
# 3.13  Interpreter algorithm and transitions
## Test 403a
**What it validates.** Select an optimal, nonconflicting enabled transition set respecting priority (variant A).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 403a, specification section 3.13.
## Test 403b
**What it validates.** Select an optimal, nonconflicting enabled transition set respecting priority (variant B).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 403b, specification section 3.13.
## Test 403c
**What it validates.** Select an optimal, nonconflicting enabled transition set respecting priority (variant C).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 403c, specification section 3.13.
## Test 404
**What it validates.** Exit all states in the selected transitions' exit set in exit order before other transition work.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 404, specification section 3.13.
## Test 405
**What it validates.** Execute selected transition executable content in document order after state exits.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 405, specification section 3.13.
## Test 406
**What it validates.** Enter transition target states in entry order after exits and transition content.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 406, specification section 3.13.
## Test 407
**What it validates.** Execute a state's onexit executable content when exiting it.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 407, specification section 3.13.
## Test 409
**What it validates.** Remove exited states from the active configuration after onexit processing and invocation cancellation.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 409, specification section 3.13.
## Test 411
**What it validates.** Add a newly entered state to the active configuration before running onentry actions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 411, specification section 3.13.
## Test 412
**What it validates.** Run the initial transition's executable content after entering a default-entry compound state and running onentry.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 412, specification section 3.13.
## Test 413
**What it validates.** Initialize the active state configuration according to the root scxml initial attribute.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 413, specification section 3.13.
## Test 415
**What it validates.** Stop processing after entering a top-level final state.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 415, specification section 3.13.
## Test 416
**What it validates.** Raise done.state.<id> after entering a compound state's final child.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 416, specification section 3.13.
## Test 417
**What it validates.** Raise done.state.<parallel-id> when every region of a parallel state has completed.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 417, specification section 3.13.
## Test 419
**What it validates.** Execute enabled eventless transitions before consuming queued events.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 419, specification section 3.13.
## Test 421
**What it validates.** Consume internal events until an enabled transition set is found, after eventless transitions are exhausted.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 421, specification section 3.13.
## Test 422
**What it validates.** Start pending invokes in document order after macrostep completion for states still active.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 422, specification section 3.13.
## Test 423
**What it validates.** After pending invokes, consume external events until one enables a transition set.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 423, specification section 3.13.
## Test 503
**What it validates.** Give targetless transitions an empty exit set.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 503, specification section 3.13.
## Test 504
**What it validates.** For external transitions, compute exit sets using the least common compound ancestor of source and targets.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 504, specification section 3.13.
## Test 505
**What it validates.** For qualifying internal transitions from a compound source to descendants, exit active descendants of the source.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 505, specification section 3.13.
## Test 506
**What it validates.** Treat an internal transition as external for exit-set purposes when source or target constraints are not met.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 506, specification section 3.13.
## Test 533
**What it validates.** Treat an internal transition from a noncompound source as external for exit-set purposes.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Incorrect behavior changes the active configuration or event order, so a conformant state machine can take the wrong transition or fail to terminate.

**ESCXML relevance.** state configuration, transition plans, runtime sequencing and internal queues.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 533, specification section 3.13.
# 4.2  Raise
## Test 144
**What it validates.** Append events raised by raise to the rear of the internal event queue.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 144, specification section 4.2.
# 4.3  Conditional executable content
## Test 147
**What it validates.** Execute only the first true if/elseif branch in document order.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 147, specification section 4.3.
## Test 148
**What it validates.** Execute else when no if/elseif condition evaluates true.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 148, specification section 4.3.
## Test 149
**What it validates.** Execute no if content when no branch is true and no else exists.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 149, specification section 4.3.
# 4.6  Foreach
## Test 150
**What it validates.** Declare the foreach item variable if it does not already exist.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 150, specification section 4.6.
## Test 151
**What it validates.** Declare the foreach index variable if supplied and not already defined.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 151, specification section 4.6.
## Test 152
**What it validates.** On invalid foreach collection or item variable, stop the block and enqueue error.execution.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 152, specification section 4.6.
## Test 153
**What it validates.** Visit foreach collection elements in defined iteration order, assigning each item before body execution.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 153, specification section 4.6.
## Test 155
**What it validates.** Execute foreach body after each item assignment, then continue to the next item.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 155, specification section 4.6.
## Test 156
**What it validates.** Stop the foreach element and its enclosing block when a child action fails.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 156, specification section 4.6.
## Test 525
**What it validates.** Iterate over a shallow snapshot so collection changes during iteration do not alter iteration behavior.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 525, specification section 4.6.
# 4.9  Executable blocks
## Test 158
**What it validates.** Execute statements in an executable-content block in document order.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 158, specification section 4.9.
## Test 159
**What it validates.** Stop executing remaining statements in a block after an executable-content error.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Action ordering and error boundaries must be predictable; otherwise data and generated events diverge across implementations.

**ESCXML relevance.** generated executable-content actions and error propagation.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 159, specification section 4.9.
# 5.3  Data initialization and binding
## Test 276
**What it validates.** Accept environment-supplied top-level data values at session instantiation and override declared initial values.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 276, specification section 5.3.
## Test 277
**What it validates.** For illegal data initialization values, enqueue error.execution and create an empty data entry.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 277, specification section 5.3.
## Test 279
**What it validates.** With early binding, create and initialize all data elements at document initialization.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 279, specification section 5.3.
## Test 280
**What it validates.** With late binding, create data elements at startup but initialize a state's values on first entry before onentry.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 280, specification section 5.3.
## Test 550
**What it validates.** Evaluate a data expr at the time determined by binding and assign its result.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 550, specification section 5.3.
## Test 551
**What it validates.** Use inline child content as a data element's value at its binding-defined initialization time.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 551, specification section 5.3.
## Test 552
**What it validates.** Fetch a data src resource at its binding-defined initialization time and assign the result.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 552, specification section 5.3.
# 5.4  Assignment
## Test 286
**What it validates.** Enqueue error.execution when assign targets an invalid datamodel location.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 286, specification section 5.4.
## Test 287
**What it validates.** Write a legal evaluated value to a valid assign location.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 287, specification section 5.4.
## Test 487
**What it validates.** Enqueue error.execution when an assigned value is illegal for its destination.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 487, specification section 5.4.
# 5.5  Completion data
## Test 294
**What it validates.** Evaluate donedata param/content and attach resulting data to the completion event's _event.data.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 294, specification section 5.5.
# 5.6  Content
## Test 527
**What it validates.** Evaluate content expr and use the resulting value as content output.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 527, specification section 5.6.
## Test 528
**What it validates.** When content expr evaluation fails, enqueue error.execution and output an empty string.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 528, specification section 5.6.
## Test 529
**What it validates.** Use child content as the content output when no expr attribute is provided.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 529, specification section 5.6.
# 5.7  Parameters
## Test 298
**What it validates.** Enqueue error.execution for a param location that does not identify valid data.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 298, specification section 5.7.
## Test 343
**What it validates.** Ignore a param name/value pair if its location is invalid or expr evaluation fails.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 343, specification section 5.7.
## Test 488
**What it validates.** Enqueue error.execution when a param expr fails evaluation.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 488, specification section 5.7.
# 5.8  Scripts
## Test 301
**What it validates.** Reject a document when an external script cannot be fetched within the platform timeout (scripting-capable datamodels).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 301, specification section 5.8.
## Test 302
**What it validates.** Evaluate root-level script elements at document load time (scripting-capable datamodels).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 302, specification section 5.8.
## Test 303
**What it validates.** Evaluate non-root script elements during normal executable-content processing (scripting-capable datamodels).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 303, specification section 5.8.
## Test 304
**What it validates.** Allow script-declared variables to be used as location expressions (scripting-capable datamodels).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 304, specification section 5.8.
# 5.9  Expressions
## Test 307
**What it validates.** For late binding, treat access to not-yet-loaded data substructure like access to nonexistent substructure.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 307, specification section 5.9.
## Test 309
**What it validates.** Treat failed or nonboolean conditional expressions as false.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 309, specification section 5.9.
## Test 310
**What it validates.** Provide In(stateID) in every datamodel to query current state membership.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 310, specification section 5.9.
## Test 311
**What it validates.** Enqueue error.execution when a location expression cannot identify a valid location.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 311, specification section 5.9.
## Test 312
**What it validates.** Enqueue error.execution when a value expression returns an illegal data value.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 312, specification section 5.9.
## Test 313
**What it validates.** Allow syntax errors in expressions to be rejected at load time or reported via error.execution at evaluation time.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 313, specification section 5.9.
## Test 314
**What it validates.** If expression errors are deferred to runtime, report illegal-value errors at the specified evaluation point.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 314, specification section 5.9.
## Test 344
**What it validates.** Enqueue error.execution when a conditional expression fails or is not a legal boolean.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 344, specification section 5.9.
# 5.10  System variables and event fields
## Test 318
**What it validates.** Bind _event when an internal or external event is dequeued, and retain it until the next event.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 318, specification section 5.10.
## Test 319
**What it validates.** Leave _event unbound at startup until an event is processed.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 319, specification section 5.10.
## Test 321
**What it validates.** Bind _sessionid to the generated session identifier at load time.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 321, specification section 5.10.
## Test 322
**What it validates.** Keep _sessionid stable until the session terminates.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 322, specification section 5.10.
## Test 323
**What it validates.** Bind _name to the root scxml name attribute at load time.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 323, specification section 5.10.
## Test 324
**What it validates.** Keep _name stable until session termination.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 324, specification section 5.10.
## Test 325
**What it validates.** Expose an _ioprocessors entry for every supported Event I/O Processor.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 325, specification section 5.10.
## Test 326
**What it validates.** Keep the _ioprocessors binding stable for the session lifetime.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 326, specification section 5.10.
## Test 329
**What it validates.** Reject attempts to modify system variables.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 329, specification section 5.10.
## Test 330
**What it validates.** Provide name, type, sendid, origin, origintype, invokeid and data fields on every _event.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 330, specification section 5.10.
## Test 331
**What it validates.** Classify _event.type as platform, internal or external based on the event source.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 331, specification section 5.10.
## Test 332
**What it validates.** Populate _event.sendid from the sender, or from the failed send identifier for send-error events.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 332, specification section 5.10.
## Test 333
**What it validates.** Leave _event.sendid blank when the sender did not supply it and the event is not a failed-send error.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 333, specification section 5.10.
## Test 335
**What it validates.** Leave _event.origin blank for events not received from an external entity.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 335, specification section 5.10.
## Test 336
**What it validates.** For external events, preferably provide origintype allowing a response to be routed using origin (SHOULD).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 336, specification section 5.10.
## Test 337
**What it validates.** Leave _event.origintype blank for internal and platform events.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 337, specification section 5.10.
## Test 338
**What it validates.** Set _event.invokeid to the originating invocation identifier for child-generated events.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 338, specification section 5.10.
## Test 339
**What it validates.** Leave _event.invokeid blank when the event did not come from an invoked child.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 339, specification section 5.10.
## Test 342
**What it validates.** Populate _event.name with the event name.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 342, specification section 5.10.
## Test 346
**What it validates.** Enqueue error.execution when code attempts to change a system variable.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Portable state-machine behavior depends on deterministic data values, evaluation timing, and consistent error reporting.

**ESCXML relevance.** datamodel initialization, expression evaluation and event payload storage.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 346, specification section 5.10.
# 6.2  Sending events
## Test 172
**What it validates.** Evaluate send eventexpr when send executes and use the result as event.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 172, specification section 6.2.
## Test 173
**What it validates.** Evaluate send targetexpr when send executes and use the result as target.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 173, specification section 6.2.
## Test 174
**What it validates.** Evaluate send typeexpr when send executes and use the result as type.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 174, specification section 6.2.
## Test 175
**What it validates.** Evaluate send delayexpr when send executes and use the result as delay.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 175, specification section 6.2.
## Test 176
**What it validates.** Evaluate send param values at send execution and deliver them unchanged.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 176, specification section 6.2.
## Test 178
**What it validates.** Preserve all send param/namelist entries, including duplicates (manual verification).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 178, specification section 6.2.
## Test 179
**What it validates.** Evaluate send content when send executes and deliver the resulting content unchanged.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 179, specification section 6.2.
## Test 183
**What it validates.** Generate a send identifier and store it in idlocation when requested.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 183, specification section 6.2.
## Test 185
**What it validates.** Interpret send delay as an interval and dispatch only after it elapses.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 185, specification section 6.2.
## Test 186
**What it validates.** Evaluate send arguments when send executes, not when delayed delivery occurs.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 186, specification section 6.2.
## Test 187
**What it validates.** Discard pending delayed sends if the originating session terminates before delivery.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 187, specification section 6.2.
## Test 194
**What it validates.** Enqueue error.execution for an unsupported or invalid send target.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 194, specification section 6.2.
## Test 198
**What it validates.** Default send type to the standard SCXML Event I/O Processor when type/typeexpr is omitted.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 198, specification section 6.2.
## Test 199
**What it validates.** Enqueue error.execution when the specified send processor type is unsupported.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 199, specification section 6.2.
## Test 200
**What it validates.** Support the standard SCXML Event I/O Processor type identifier.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 200, specification section 6.2.
## Test 205
**What it validates.** Transmit send content without altering it.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 205, specification section 6.2.
## Test 521
**What it validates.** Enqueue error.communication when a send cannot be dispatched.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 521, specification section 6.2.
## Test 553
**What it validates.** Discard a send without delivery if evaluating its arguments fails.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 553, specification section 6.2.
# 6.3  Canceling delayed sends
## Test 207
**What it validates.** Do not let cancel remove delayed events belonging to a different session.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 207, specification section 6.3.
## Test 208
**What it validates.** Make a best effort to cancel all delayed events with the specified send ID (SHOULD).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 208, specification section 6.3.
## Test 210
**What it validates.** Evaluate cancel sendidexpr at cancel execution and use its result as sendid.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 210, specification section 6.3.
# 6.4  Invocation
## Test 215
**What it validates.** Evaluate invoke typeexpr when invoke executes.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 215, specification section 6.4.
## Test 216
**What it validates.** Evaluate invoke srcexpr when invoke executes.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 216, specification section 6.4.
## Test 220
**What it validates.** Support the standard SCXML invocation type identifier.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 220, specification section 6.4.
## Test 223
**What it validates.** Generate an invoke ID and write it to idlocation when requested.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 223, specification section 6.4.
## Test 224
**What it validates.** Format generated invoke IDs as stateid.platformid.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 224, specification section 6.4.
## Test 225
**What it validates.** Ensure the platform-generated part of invoke IDs is unique within the session.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 225, specification section 6.4.
## Test 226
**What it validates.** Start a new logical invoked service and pass its src/content/param input.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 226, specification section 6.4.
## Test 228
**What it validates.** Track invokeid and include it on events returned by the invoked service.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 228, specification section 6.4.
## Test 229
**What it validates.** With autoforward enabled, forward an exact copy of every external event to the invoked service.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 229, specification section 6.4.
## Test 230
**What it validates.** Preserve all event fields when autoforwarding to an invoked process (manual verification).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 230, specification section 6.4.
## Test 232
**What it validates.** Allow an invoked service to return multiple events while processing.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 232, specification section 6.4.
## Test 233
**What it validates.** Execute the matching invoke finalize handler immediately before processing an event from that service.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 233, specification section 6.4.
## Test 234
**What it validates.** Do not execute finalize handlers belonging to unrelated invokes.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 234, specification section 6.4.
## Test 235
**What it validates.** Emit done.invoke.<id> to the parent's external queue when an invoked service completes.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 235, specification section 6.4.
## Test 236
**What it validates.** Do not emit further child-service events after its done.invoke event.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 236, specification section 6.4.
## Test 237
**What it validates.** Cancel a child invocation when the parent exits the containing state before child completion.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 237, specification section 6.4.
## Test 239
**What it validates.** Interpret invoked src/content as executable markup for supported markup-service types.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 239, specification section 6.4.
## Test 240
**What it validates.** Inject invoke param/namelist values into the invoked service's datamodel for supported service types.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 240, specification section 6.4.
## Test 241
**What it validates.** Treat invoke param and namelist inputs equivalently.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 241, specification section 6.4.
## Test 242
**What it validates.** Treat invoke src and content inputs equivalently.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 242, specification section 6.4.
## Test 243
**What it validates.** Use invoke param values to override matching top-level data IDs in invoked SCXML sessions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 243, specification section 6.4.
## Test 244
**What it validates.** Use invoke namelist values to override matching top-level data IDs in invoked SCXML sessions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 244, specification section 6.4.
## Test 245
**What it validates.** Do not add unmatched invoke param/namelist names as new data entries in invoked SCXML sessions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 245, specification section 6.4.
## Test 247
**What it validates.** Enqueue done.invoke.<id> in the parent's external queue when the invoked SCXML session reaches top-level final.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 247, specification section 6.4.
## Test 250
**What it validates.** Execute all active child-state onexit handlers when canceling an invoked SCXML session (manual verification).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Manual observation required by W3C.

**Source.** W3C assertion 250, specification section 6.4.
## Test 252
**What it validates.** Discard events arriving from an invocation after it has been canceled.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 252, specification section 6.4.
## Test 253
**What it validates.** Support SCXML Event I/O communication between parent and invoked SCXML sessions.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 253, specification section 6.4.
## Test 530
**What it validates.** Evaluate invoke child content when invoke executes and pass it to the invoked service.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 530, specification section 6.4.
## Test 554
**What it validates.** Abandon invoke without further action if evaluating invoke arguments fails.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Messages and child sessions must be delivered, canceled, and completed consistently, including across asynchronous boundaries.

**ESCXML relevance.** client-owned scheduling, send/invoke callbacks and session routing.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 554, specification section 6.4.
# B.1  Null datamodel
## Test 436
**What it validates.** For the null datamodel, In(stateID) is true exactly when the state is active.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Even a minimal datamodel must report active state membership correctly.

**ESCXML relevance.** null-datamodel predicates.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 436, specification section B.1.
# C.1  SCXML Event I/O Processor
## Test 189
**What it validates.** Route send target #_internal into the sender's internal queue.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 189, specification section C.1.
## Test 190
**What it validates.** Route #_scxml_<sessionid> to the named session's external queue.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 190, specification section C.1.
## Test 191
**What it validates.** Route #_parent to the invoking parent's external queue.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 191, specification section C.1.
## Test 192
**What it validates.** Route #_<invokeid> to the external queue of a child session created by invoke.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 192, specification section C.1.
## Test 347
**What it validates.** Support intersession messaging using the SCXML Event I/O Processor.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 347, specification section C.1.
## Test 348
**What it validates.** Map the transmitted event name to the receiving _event.name field.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 348, specification section C.1.
## Test 349
**What it validates.** Transmit a reply URI as source and map it to receiving _event.origin.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 349, specification section C.1.
## Test 350
**What it validates.** Use transmitted target to choose the destination SCXML session.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 350, specification section C.1.
## Test 351
**What it validates.** Preserve send ID across transport, leaving it blank when none was supplied.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 351, specification section C.1.
## Test 352
**What it validates.** Transmit sourcetype=scxml and map it to receiving _event.origintype.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 352, specification section C.1.
## Test 354
**What it validates.** Copy transmitted event data so sender and receiver cannot mutate each other's data.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 354, specification section C.1.
## Test 495
**What it validates.** Convert a valid incoming SCXML I/O message to an event and enqueue it correctly.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 495, specification section C.1.
## Test 496
**What it validates.** Enqueue error.communication when the destination session is inaccessible or nonexistent.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 496, specification section C.1.
## Test 500
**What it validates.** If BasicHTTP is supported, retain the scxml _ioprocessors entry and its reply location (conditional mandatory assertion).

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 500, specification section C.1.
## Test 501
**What it validates.** Expose a usable SCXML Event I/O address in _ioprocessors.scxml.location.

**This means.** When this condition occurs, the processor must apply the stated rule at the specified point in SCXML processing; it must not silently substitute another action, timing, queue, or value.

**Why it matters.** Inter-session communication requires correct routing and metadata preservation so receivers observe the intended event.

**ESCXML relevance.** event transport, session addressing and message metadata.

**Verification.** Automatic W3C test fixture.

**Source.** W3C assertion 501, specification section C.1.
# Sources and scope notes
Primary source: W3C SCXML 1.0 Implementation Report Plan (10 March 2015), Tests and Results / Appendix A Assertion Manifest. https://www.w3.org/Voice/2013/scxml-irp/

Specification: https://www.w3.org/TR/scxml/

The report distinguishes conformance classification from test type. Tests 403a, 403b and 403c exercise one assertion through three fixtures. Test 500 is marked mandatory in the W3C table but explicitly conditional on BasicHTTP support; it does not require implementing BasicHTTP itself. Scripting-related mandatory tests apply to datamodels that support scripting. The synopsis does not assert that ESCXML currently passes any particular test.
