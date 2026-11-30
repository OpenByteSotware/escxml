# ESCXML embedded runtime 0.4.0

ANSI C90 embedded state-machine runtime with generated row-displacement state/event lookup and generated selector functions.

## Dispatch model

1. The row-displacement arrays locate one selector ID using a fixed number of indexed ROM reads. This portion is O(1) and never scans states, events, or transitions.
2. The generated selector uses a C `switch` or a fixed sequence of conditions to return one transition ID.
3. The runtime executes that transition directly. It does not loop over guard candidates.

A C compiler is free to lower `switch` into a jump table, comparison tree, or comparison sequence. Selector work is bounded by generated code and does not grow with the total state-machine size, but it is not claimed to be strict O(1) for arbitrary guards.

## Memory behavior

* No guard-key tables.
* No cached guard state.
* No dynamic allocation.
* No runtime table construction.
* No guard function pointer in each transition descriptor.
* State, transition, selector and row-displacement arrays are `static const` and use `PROGMEM` on classic AVR.

## Generated selector example

    ESCX_SELECTOR_BEGIN(Machine_SelectMode)
        MachineData *data;
        (void)event_data;
        data = (MachineData *)machine->instance;
        ESCX_SELECTOR_SWITCH(data->mode)
            ESCX_SELECTOR_CASE(0, MACHINE_TRANSITION_MODE0)
            ESCX_SELECTOR_CASE(1, MACHINE_TRANSITION_MODE1)
            ESCX_SELECTOR_DEFAULT(ESCX_NO_TRANSITION)
        ESCX_SELECTOR_SWITCH_END()
    ESCX_SELECTOR_END()

Unconditional transitions use a selector that immediately returns one transition ID. This costs one selector call but keeps one compact and portable runtime representation.

## Platform support

Normal ARM, x86, Windows, Linux and Green Hills builds use ordinary const reads. Define `ESCX_PLATFORM_AVR=1` for classic AVR targets to enable `PROGMEM` and typed `memcpy_P` reads for function pointers.

## Strict validation

    gcc -std=c89 -pedantic-errors -Wall -Wextra -Werror \
      -Iinclude -Iexample src/*.c example/SimpleMachine.c \
      tests/test_state_machine.c -o escxml_test

The package tests switch-selected transitions, an unconditional selector, and the no-match path.


## builds
cmake -S . -B build-vs -G "Visual Studio 18 2026"

cmake -S . -B build-vs -G "Visual Studio 18 2026" -DCMAKE_TOOLCHAIN_FILE=C:/vcpkg/scripts/buildsystems/vcpkg.cmake -DESCX_BUILD_TESTS=ON

### Stage 35: generated ordered history maps

Optional `ESCX_HistoryMap` tables let generated code enumerate only the states relevant to each history slot. Capture and restore avoid whole-machine state scans, and deep restoration follows generator-supplied entry order. The legacy scan path remains available when no map is configured.


#### Stage 36: generated invoke ownership and deferred startup

Optional `ESCX_InvokeMap` tables provide per-state contiguous invoke ranges. Entry schedules invokes, eventless stabilization completes, and only invokes whose owners remain active are initialized and started. Exit clears pending starts and cancels active invokes before exit content.


##### Stage 37: current-event scoping

Eventless selection and executable content now observe a neutral `_event`. The event that drives a macrostep is retained separately as structured triggering-event context, allowing platform errors raised during eventless stabilization to identify the correct external or internal event without leaking that event through `_event`.


####### Stage 38: generated complete-configuration exit order

An optional `ESCX_ExitOrder` gives termination and explicit stop a generated deepest-first, reverse-document-order state sequence. The stop path performs one bounded pass over this ROM table, exits only active states, and avoids repeated whole-definition scans. The legacy scan remains available when no exit order is configured.


### Stage 39: event acceptance semantics

A valid event whose macrostep completes returns `ESCX_STATUS_PROCESSED`, whether or not a transition was enabled. `ESCX_StateMachineGetLastMacrostepResult()` separately reports event acceptance, whether any transition was taken, and the number of transition microsteps executed.


### Stage 40: error-event hardening

A queued platform error owns a stable structured payload and keeps the recursion latch set until that exact event has been consumed. Additional failures while an error is pending update diagnostics without overwriting or recursively enqueueing the pending platform event. Queue-full delivery leaves the latch clear so a later report can retry.


### Stage 41: startup rollback and failure cleanup

Startup is now transactional from the runtime's perspective. Failures during early data initialization, initial entry, eventless stabilization, queued internal-event processing, or deferred invoke startup exit every state that was successfully entered, cancel active invokes and delayed sends, clear queues and pending invoke work, and return the machine to a stopped, restartable state. Parallel child-entry failures preserve their original status instead of being collapsed to `ESCX_STATUS_INVALID_ARGUMENT`.


### Stage 42: generated history validation and deep-history conformance

Generated history maps are now validated against their actual history pseudo-state and owner. Every slot must have exactly one history state, mapped states must be unique descendants of that owner, shallow history may contain only direct children, and deep-history entries must be in ancestor-before-descendant and document order. History pseudo-states cannot be recorded as configuration states. These guarantees make generated deep-history restoration deterministic for nested compound and parallel configurations.


#### Stage 43: generated event-hierarchy validation

Event-prefix parent tables are now validated as an acyclic forest before they are installed. Configuration rejects self-cycles, multi-event cycles, out-of-range parents, and attempts to replace matching tables while the interpreter is running. This keeps hierarchical event matching deterministic and prevents malformed generated metadata from being silently truncated by the runtime probe bound.


#### Stage 44: SCXML 1.0 conformance mapping

The runtime now ships `conformance/SCXML_1_0_CONFORMANCE.md`, which defines the embedded processor profile, maps major SCXML 1.0 semantic areas to existing ESCXML runtime facilities and regression stages, separates generator/datamodel responsibilities from runtime behavior, and defines the policy for mapping the W3C Implementation Report Plan state machines into deterministic GoogleTest coverage. Stage 44 intentionally changes no macrostep execution path; future stages should be driven by explicit W3C test dispositions and observed gaps.


##### Stage 45: complete generated effective-dispatch validation

Fast dispatch configuration now proves, before the interpreter starts, that every generated atomic/final-state and event lookup exactly matches the hierarchical SCXML selection represented by the baseline state tables, including event-prefix fallback, wildcard matching, and ancestor-state precedence. Generated eventless selectors are likewise checked against effective ancestor lookup. Validation can be O(states * events * hierarchy) at configuration time; normal running dispatch remains one row-displacement lookup per active atomic state with no added scans or heap use.


##### Stage 46: generated transition-domain validation

`ESCX_StateMachineValidateTransitionDomains()` validates generated transition metadata before startup. Targetless transitions must have no exit/entry plans; non-targetless transitions must identify a valid source with the correct generated depth and valid non-empty plans. Generated exit plans must be unique and deepest-first/reverse-document-order, entry plans unique and ancestor-first/document-order. External transitions must exit the source or one of its ancestors. Internal transitions are restricted to compound sources, must not exit that source, and their generated entry plan must remain within the source subtree. The validator is explicitly configuration/test-time so normal microstep execution continues to consume the generated plans without additional transition-domain searches.


####### Stage 47: generated conflict-map semantic validation

`ESCX_StateMachineConfigureConflictMap()` now validates every generated transition-pair bit against the conflict relation implied by the validated generated exit plans. The map must be symmetric, its diagonal must mark each transition as conflicting with itself, targetless transitions must not conflict with distinct transitions, and two targeted transitions conflict exactly when their exit-state sets intersect. Configuration rejects any missing or spurious bit before installing the map. Normal transition selection still uses one ROM bit lookup, preserving the O(1) pair-conflict hot path.

This implements the generated-metadata boundary for the W3C SCXML transition-selection algorithm: after enabled transitions are identified, conflicting transitions are those whose exit sets intersect. Descendant-source transitions preempt conflicting ancestor-source transitions; otherwise document order resolves conflicts. ESCXML already performs preemption in `AddEnabledTransition`; Stage 47 proves that its optional generated bitmap encodes the same exit-set conflict predicate used by the normative algorithm.


######## Stage 48: normative transition preemption validation

Transition conflict resolution now uses the W3C SCXML source-ancestry rule rather than treating greater source depth as proof of descent. A candidate preempts a conflicting existing transition only when its source is a proper descendant of the existing source; when the sources are equal or unrelated, document order decides. Optional generated `ESCX_PreemptionMap` ROM metadata provides an O(1) runtime relation. `ESCX_StateMachineConfigurePreemptionMap()` validates every generated bit against actual state ancestry and document order before startup. Without a map, the corrected bounded ancestry fallback is used.


######### Stage 49: exact fast-dispatch validation

`ESCX_StateMachineConfigureFastDispatch()` now requires exact equality between every authoritative generated fast event lookup and the effective hierarchical selector obtained from the baseline state/event tables. A generated entry is rejected both when a required selector is missing and when a spurious selector is present where hierarchical SCXML event matching finds no transition selector. Event-prefix, wildcard and ancestor-state flattening remain covered by the same comparison; eventless mappings were already exact and remain unchanged. Configuration-time validation may scan states, events and bounded ancestry, while normal event dispatch remains one row-displacement ROM lookup per active atomic state with no fallback scan or heap use.


########## Stage 50: W3C IRP manifest and exact disposition gate

The repository now includes `conformance/W3C_IRP_MANIFEST.csv` as a machine-readable mapping from official W3C SCXML assertion/test IDs to ESCXML responsibility, disposition, evidence and next action. `MAPPED` is intentionally distinct from `PASS`: a similar local regression test is not an official W3C pass until the W3C machine is imported and reaches its success verdict. A GoogleTest gate validates schema, unique assertion IDs, allowed dispositions and explicit follow-up for every gap. The initial core manifest identifies exact transition-domain gaps for assertions 504, 506 and 533, making future runtime work test-driven instead of speculative. No event-processing path changes in this stage.


########### Stage 51: exact generated transition-domain metadata

Optional `ESCX_TransitionDomainMap` metadata records each transition's generated target range, effective transition type and computed transition domain. Configuration validates target IDs, legal internal-transition eligibility, external normalization required by W3C assertions 506/533, and the least common compound ancestor required by assertion 504. Generated exit plans must contain only proper descendants of the validated domain. The runtime loop still executes precomputed exit and entry plans directly; target and LCCA work occurs only during generation and optional startup validation.


############ Stage 52: W3C cancel idempotence

Generated `<cancel>` executable content is now idempotent when its send ID has no pending delayed send. `ESCX_StateMachineCancelSend()` retains `ESCX_STATUS_SEND_NOT_FOUND` as a useful host API diagnostic, while `ESCX_StateMachineExecuteContent()` treats that result as successful completion of the SCXML `<cancel>` instruction and does not enqueue `error.execution`. Actual timer-cancellation failures still report `error.execution` and stop the executable block. The operation remains bounded by `ESCX_MAX_DELAYED_SENDS`, a compile-time fixed capacity independent of total state-machine size.


############# Stage 53: internal-target send constraints

SCXML internal-queue sends are now accepted only with zero delay. Both generated targeted sends using the internal I/O processor and the legacy internal send request reject a positive delay as `ESCX_STATUS_INVALID_TARGET`, record `ESCX_ERROR_EXECUTION`, and avoid allocating a delayed-send slot or starting a platform timer. Zero-delay internal sends retain FIFO internal-queue behavior. The new validation is a fixed set of field comparisons, so it adds O(1) work independent of state, transition, event, or hierarchy size.


############## Stage 54: done.state payload scope

A final state's generated `donedata` payload is now attached only to the `done.state.*` event for that final state's immediate compound parent. If the completion also causes an enclosing parallel state to complete, the parallel state's separate `done.state.*` event carries no payload instead of incorrectly reusing the payload from whichever region completed last. Completion latches and generated done-event IDs remain unchanged. The runtime adds only one parent comparison per emitted completion event and does not scan additional states.


############### Stage 55: invoke finalize event-scope cleanup

Invoke `finalize` callbacks still execute synchronously with the child event installed as the current `_event`, and a queued child or `done.invoke.*` transition still observes the complete normalized invoke descriptor. When no done event is generated, when queueing fails, when finalize fails, or when an invoke event is accepted while another macrostep is already processing, the temporary finalize event scope is now cleared before the API returns. This prevents a child event from leaking into unrelated host code or later eventless execution. The successful standalone delivery path is unchanged and ends neutral after stabilization. The change is O(1): it performs only fixed descriptor resets and adds no searches.


################ Stage 56: internal I/O event normalization

Events sent through the SCXML internal I/O processor are normalized before enqueueing: `_event.type` is `internal`, `_event.origintype` identifies the SCXML processor origin, and `_event.invokeid` is absent, while send ID and payload are preserved. Normalization copies one fixed-size event descriptor and changes three fields, adding O(1) runtime work independent of diagram size.


################# Stage 57: done.invoke deferred-scope cleanup

When an invoked child completes while the parent is already executing a macrostep, `finalize` still runs synchronously with the normalized `done.invoke.*` descriptor installed as `_event`, and the completion event remains queued for later internal processing. The temporary finalize scope is now cleared before `ESCX_StateMachineCompleteInvokeEvent()` returns, matching the ordinary child-event path corrected in Stage 55. The queued completion retains its name, type, invoke ID, send ID and payload and becomes `_event` again only when stabilization consumes it. This adds one fixed descriptor reset, O(1) independent of machine size.


################## Stage 58: delayed-send event-origin conformance

Timer expiry is an implementation mechanism, not the SCXML event origin. Delayed sends now preserve SCXML send semantics when delivered: generated targeted sends and legacy delayed sends use `ESCX_EVENT_ORIGIN_SCXML`, while retaining the generated event type, invoke ID, send ID, target and payload. The timer ID remains private delayed-send bookkeeping. This corrects `_event.origintype` for delayed deliveries without adding state-machine searches, allocations or hierarchy traversal. Runtime cost remains O(1) apart from the existing fixed-capacity delayed-send slot lookup.


################### Stage 59: delayed-send sender-scope isolation

`ESCX_StateMachineTimerExpired()` no longer installs the released outgoing delayed event as the sending machine's current or triggering `_event` before routing it. The destination path owns event scope: current-session delivery binds the event during its macrostep, parent delivery binds only the parent, and custom, remote-session, or invoked-child forwarding leaves the sender's current event unchanged. This removes one fixed descriptor write from timer expiry and adds no searches, allocations, or hierarchy traversal. Delayed-send lookup remains bounded by the fixed `ESCX_MAX_DELAYED_SENDS` capacity.


#################### Stage 60: exact transition target-entry validation

`ESCX_StateMachineConfigureTransitionDomainMap()` now proves that each generated non-targetless entry plan contains every explicit target and every proper ancestor from the validated transition domain down to that target. It also rejects entry-plan states equal to or outside the transition domain. This closes a generated-metadata gap where a correct LCCA/domain could be paired with an incomplete entry plan that skipped a required target ancestor. Validation runs only during configuration/startup; the macrostep loop continues to execute the generated entry plan directly with no target or ancestry search.


##################### Stage 61: W3C `_event` lifetime correction

The current `_event` descriptor now remains bound to the most recently dequeued internal or external event until another event is processed, or until a new session, stop, rollback, or termination resets the interpreter. Eventless selection and executable content reached during stabilization therefore observe the event that initiated the current processing sequence. Startup eventless execution remains neutral because no event has yet been processed. Invoke `finalize` uses a temporary child-event scope and restores the previously bound event before returning; a queued invoke event replaces `_event` only when it is later dequeued. The hot path removes the prior neutral-descriptor reset from every eventless probe and adds no diagram-size-dependent work.


###################### Stage 62: complete generated entry-configuration validation

Transition-domain configuration now proves that generated entry plans form complete SCXML configurations. Every entered parallel state must contain every non-history child region and recursively provide each region's compound initial descendants. Every entered compound state must select exactly one child branch; when no explicit descendant branch is represented, its generated initial plan or legacy initial-child path must be present. Invalid plans that omit a parallel region, omit a compound initial state, select incompatible compound siblings, or stop at a non-atomic branch are rejected before startup. Runtime microsteps remain unchanged and continue to execute the generated plan directly.


#### Stage 62 regression correction: legacy compound entry closure

Complete entry-configuration validation now accepts generated compound-state metadata that uses the existing `initial_child` representation without a generated child range. Parallel states still require complete child-region metadata. This preserves Stage 62 rejection of incomplete configurations while avoiding false rejection of valid Stage 51 and Stage 60 fixtures. Runtime microstep processing is unchanged.


#### Stage 63: exact invocation-instance identity

Invocation startup now issues an `ESCX_InvokeToken` containing the generated descriptor index and a nonzero generation. Initialize, start, cancel, child-event delivery, completion, and parent linkage use the exact token. Events and completions whose token does not match the currently active generation are rejected before finalize or queue delivery, preventing a canceled invocation's late asynchronous result from being routed to a later invocation that reuses the same descriptor. The API change is intentionally breaking. ESCXML remains single-threaded internally; client code owns any threads, processes, interrupt handoff, or other concurrency and must serialize calls into a state-machine instance. The runtime remains strict ANSI C90, heap-free, and library-independent.


##### Stage 63 compile correction

The Stage 63 breaking invocation-token migration is now applied consistently to all invocation callbacks, completion calls, parent linkage, standalone C tests, and GoogleTest fixtures. Transition selector callbacks retain their original two-argument `ESCX_SelectorFunction` signature. The standalone ANSI C test constructs tokens with ordinary C90 assignments rather than C99 compound literals.


####### Stage 64: exact generated invoke-map partition validation

`ESCX_StateMachineConfigureInvokeMap()` now proves that generated per-state invoke ranges form an exact partition of every configured invoke descriptor. Configuration rejects overlapping ranges, duplicate descriptor coverage, omitted descriptors, invalid descriptor owners, and ranges whose descriptor owner differs from the mapped state. Validation uses fixed stack storage bounded by `ESCX_MAX_INVOKES` and runs only before startup. Invocation scheduling and cancellation keep their generated contiguous-range lookup and gain no runtime scans or allocations.


######## Stage 65: checked selector evaluation

`ESCX_SelectorFunction` now returns an `ESCX_ProcessStatus` and writes the selected transition through an output parameter. A successful false guard writes `ESCX_NO_TRANSITION`; an expression or external predicate failure returns its status. The runtime records and queues `error.execution`, treats the failed condition as false, and continues the SCXML selection algorithm. Generated row-displacement dispatch remains one indexed selector lookup per active atomic state, followed by one selector call and fixed status checks. No state, transition, or event collection scan was added to the generated fast-dispatch path. The API change is intentionally breaking and all project fixtures have been migrated.


######### Stage 65 selector-fixture control-flow correction

The Stage 65 automated selector-signature migration had flattened two conditional early returns in the Stage 37 and Stage 61 regression fixtures. Both eventless selectors therefore returned before capturing or selecting their eventless transition. Their explicit block structure is restored. This is a unit-test fixture correction; the checked-selector engine behavior and O(1) dispatch path are unchanged.


########## Stage 66: checked invocation cancellation

`ESCX_InvokeCancelFunction` now returns an `ESCX_ProcessStatus`. State exit invalidates the local invocation token before calling the client cancellation callback, so any concurrent or late child event is rejected even when cancellation fails. A failed callback records and queues `error.communication`, preserves the first cancellation failure, and propagates it from normal microstep exit. Generated invoke ranges remain contiguous and cancellation visits only invokes owned by the exited state; no scan proportional to total machine states, events, or transitions was added. The API change is intentionally breaking and project fixtures were migrated.


########### Stage 67: transactional invocation completion

`ESCX_StateMachineCompleteInvokeEvent()` now keeps the exact invocation instance active until completion has been fully accepted. It validates the done event and queue capacity, evaluates generated donedata, executes finalize, and publishes the normalized `done.invoke.*` event before invalidating the invocation token. Donedata failure, finalize failure, invalid event metadata, or queue exhaustion leaves the invocation active so the client can correct the condition and retry completion with the same token. Completion without a done event commits immediately after successful finalize. The path adds only fixed checks and one queue-capacity query; it performs no state, transition, event, or hierarchy scan.


############ Stage 67 queue-preflight correction

Invocation completion now validates the done-event ID and confirms internal queue capacity before evaluating generated donedata or executing finalize. A full queue therefore has no callback side effects, leaves the invocation active, and permits an exact-token retry after capacity becomes available. The correction is a fixed O(1) preflight check and does not change event-loop dispatch complexity.


############# Stage 68: precise invocation-startup error classification

Deferred invocation startup now classifies generated input and initialization evaluation failures as `error.execution`, while a missing start callback or a client service-start failure is reported as `error.communication`. `StartPendingInvokes()` performs the classification at the failing phase, and stabilization no longer rewrites every startup failure as execution error. The invocation remains inactive on either failure and startup rollback remains restartable. The event-loop path adds no search or diagram-size-dependent work; classification is a fixed branch on the already selected callback phase.


############## Stage 69: delayed-send generation identity

Delayed timers now carry an `ESCX_DelayedSendToken` containing the fixed delayed-send slot and a nonzero generation. Timer-start callbacks receive the token and expiry must return both the token and the client timer ID. Expiry validates the slot, generation, active flag, and timer ID in O(1), so a late callback from a canceled send cannot release a newer send that reused either the slot or timer ID. Timer creation, cancellation, and synchronization remain client-owned; the runtime adds no library, thread, process, heap, or platform dependency. The API change is intentionally breaking.


############### Stage 70: lossless platform-error delivery under queue pressure

When the fixed internal queue is full, `ReportErrorInternal()` now retains the first structured platform error in the existing fixed pending payload and marks it for delivery instead of silently losing the SCXML `error.execution` or `error.communication` event. Stabilization retries publication after eventless priority and whenever queue capacity becomes available. Later errors update host diagnostics but do not overwrite the retained pending event. The mechanism uses no heap and adds only fixed flag checks to the stabilization loop; queue operations remain O(1). Session start, stop, rollback, completion, and explicit clear reset the pending state.


################ Stage 70 pending-error retry correction

`ESCX_StateMachineClearError()` now clears `pending_error_delivery` as documented. A later host report made while the interpreter is idle now first retries the retained queue-full error, stabilizes it when publication succeeds, and then returns the caller's diagnostic status without overwriting the first structured payload. Reports made during an active macrostep remain suppressed while a retained error is pending. The retry adds only fixed flag and queue operations and remains O(1).


################# Stage 71: transactional delayed-send expiry under queue pressure

Timer expiry no longer consumes a delayed-send slot before delivery acceptance is known. If a current-session delivery encounters a full fixed external queue, `ESCX_StateMachineTimerExpired()` returns `ESCX_STATUS_QUEUE_FULL` and retains the exact slot, generation, timer ID, event descriptor, target, send ID, and payload. The client can retry the same expiry token and timer ID after queue capacity becomes available. Successful delivery and non-retryable failures still release the slot exactly once. Expiry validation remains O(1) with direct slot, generation, and timer-ID checks.


################## Stage 72: transactional invoked-child event acceptance

`ESCX_StateMachineReceiveInvokeEventDescriptor()` now preflights the fixed internal queue before executing invoke finalize content. If the queue is full, the API returns `ESCX_STATUS_QUEUE_FULL` with no finalize callback side effect and leaves the exact invocation token active, allowing the client to retry the same child event after capacity becomes available. Event validation still precedes the queue check. A successful retry normalizes the event origin and invocation ID, executes finalize once, and publishes the event once. The change adds one O(1) queue-capacity check and no state, transition, event, or hierarchy scan.


################### Stage 73: reentrant invocation startup publication

Deferred invocation startup publishes the exact token as active before the client start callback. The invoked processor may synchronously deliver an event or complete from start. Synchronous completion is not reactivated afterward. A failed start invalidates the exact still-active generation and remains classified as error.communication. Initialization still precedes publication and remains error.execution on failure. Runtime work is O(1).


#################### Stage 74: exact transition-domain gap reconciliation

The W3C IRP manifest no longer reports assertions 504, 506, and 533 as runtime gaps. Stage 51 already added exact generated target/domain metadata and validates the external least common compound ancestor. It also normalizes an internal declaration to effective external semantics when the source is not compound or any target is not a proper descendant. Stages 60 and 62 additionally prove exact target paths and complete entry configurations. Stage 74 adds focused normalization regressions and changes those manifest rows from GAP to MAPPED, not PASS: official W3C machines still require import and end-to-end success verdicts. The manifest gate now permits zero known GAP rows while continuing to require an explicit next action for every future GAP. No event-loop code changed and runtime complexity remains unchanged.


#### Stage 75: strict O(1) generated-metadata profile

`ESCX_RUNTIME_PROFILE_STRICT_O1` makes the generated fast-path contract explicit. Before a session starts, the runtime now rejects a machine unless it has exact fast event and eventless dispatch, conflict and preemption maps, transition-domain metadata, a caller-owned microstep workspace, and generated complete-configuration exit order. Machines with invokes additionally require the exact invoke ownership map; machines with history require generated ordered history metadata and storage. The compatibility profile remains the default so existing manually assembled fixtures continue to run.\n\nStrict-profile validation is intentionally startup-time work. It prevents hierarchy walks and whole-definition fallback paths from being selected during normal operation. The macrostep complexity contract remains output-sensitive: metadata resolution is independent of total machine size and hierarchy depth, while the runtime must still execute the transitions, exits, actions, entries, event deliveries, and invoked services required by the SCXML semantics. Stage 75 establishes the mandatory metadata boundary; later stages replace remaining selected-set sorting and plan merging with fully generated resolved microstep plans.


#### Stage 76: output-sensitive invoke scheduling and autoforwarding

Pending invocation startup now uses a fixed intrusive FIFO indexed by invoke descriptor. Scheduling, duplicate suppression, cancellation, and dequeue are O(1); stabilization visits only descriptors that are actually pending rather than scanning every configured invoke. Generated per-state invoke ranges preserve document order.

Active autoforward invocations are maintained in a compact fixed list with an O(1) descriptor-to-position map. External-event forwarding visits only active invokes whose descriptors request autoforward. Activation, synchronous completion, ordinary completion, cancellation, failed start, rollback, stop, and restart maintain the list without heap allocation. Autoforward cost is O(F), where F is the number of active autoforward destinations that must observably receive the event, independent of total configured invokes.


##### Stage 77: O(1) active atomic-state updates

The active atomic configuration now maintains a direct state-to-slot position map. Duplicate detection, insertion, membership maintenance, and removal are O(1), independent of the number of active parallel regions. Removal swaps the final active slot into the removed slot and updates its reverse position, eliminating linear searches and array shifts.

Active atomic iteration order is no longer used as an SCXML semantic ordering mechanism. Transition conflict resolution and executable ordering remain governed by generated source ancestry, document order, conflict/preemption metadata, and generated exit/entry plans. Session initialization, restart, rollback, stop, and interpreter completion reset both the compact active list and its direct position map. The implementation remains ANSI C90, fixed-storage, heap-free, and portable across the existing targets.


#### Stage 77.1: active atomic-position sentinel correction

The Stage 77 reverse position map now uses `ESCX_NO_ATOMIC_POSITION` (`255U`) rather than `ESCX_NO_STATE` (`0U`) to mark an absent state. Position zero is a valid compact-list slot, so sharing the state sentinel caused removal of the first active atomic state to be skipped. The corrected sentinel preserves O(1) duplicate detection and swap removal while maintaining exact list-to-position consistency. Focused Stage 77 tests now use the position sentinel when checking absent reverse-map entries.


#### Stage 78: incremental completion detection

Completion propagation now maintains fixed per-state readiness and parallel completed-region counters. Final entry updates only its actual ancestor completion path; parallel completion is a direct count comparison. Exiting a completed subtree invalidates only the affected ancestor path. Hot-path completion work is O(H), bounded by hierarchy depth, rather than rescanning active atomic states and recursively visiting all regions. Startup computes required parallel-region counts once from generated child metadata. The runtime remains ANSI C90, heap-free, and fixed-storage.


##### Stage 79: compact generated history storage

When an ordered `ESCX_HistoryMap` is configured, each history slot now stores one bit per state in that slot's generated range rather than one bit per state in the entire machine. Capture and restore address the slot-local generated index directly, preserving generated ancestor-before-descendant restoration order while reducing caller-owned history RAM from `slot_count * ESCX_ACTIVE_BYTES(state_count)` to `slot_count * ESCX_ACTIVE_BYTES(max_states_in_slot)` when a uniform slot stride is used.

`ESCX_StateMachineConfigureHistoryMap()` validates that every generated slot range fits `bytes_per_slot`. Compatibility mode without a generated map retains the state-ID bitmap representation and validates full-state bitmap capacity when history is captured or restored. Runtime work remains O(K) for the states relevant to the affected history slot, with no whole-machine clearing or scan on the generated path. The implementation remains ANSI C90, heap-free, and fixed-storage.


#### Stage 80: W3C generated-test conformance harness

The repository now includes a portable command-line harness for executing generated native adapters for official W3C SCXML tests. A CSV registry identifies each test executable, expected success exit status, profile, and responsibility. The runner supports individual-test and profile filters, bounded timeouts, deterministic PASS/FAIL/SKIP/ERROR classification, machine-readable JSON, and JUnit XML for CTest and CI. Missing generated adapters are reported as SKIP rather than claimed as PASS.

Stage 80 deliberately does not parse SCXML or synthesize official test results. The future SCXML-to-C generator owns import and adapter generation; the harness provides the stable execution and evidence boundary. It uses only Python standard-library facilities and does not change the ANSI C90 engine or its event-loop complexity.
