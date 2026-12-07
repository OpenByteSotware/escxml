# ESCXML SCXML 1.0 conformance map

Baseline: ESCXML 1.41.0, Stage 139
Normative reference: W3C SCXML 1.0 Recommendation, 1 September 2015.
Test model reference: W3C SCXML 1.0 Implementation Report Plan (IRP).

## Profile

ESCXML is a generated, deterministic embedded SCXML execution runtime. The generator is responsible for XML parsing, static document validation, expression compilation, event-name internment, transition-domain/entry/exit plan construction, and generation of fast lookup tables. The runtime intentionally has no XML parser, heap allocator, or general scripting engine.

The conformance claim therefore applies to the observable behavior of valid generated SCXML documents within the supported processor profile. XML syntax/schema rejection and expression-language parsing belong to the generator, not the embedded runtime.

## Status vocabulary

- SUPPORTED: runtime behavior is represented directly and has focused regression coverage.
- GENERATED: semantics are supported through generator-produced callbacks or tables; generator and runtime together form the processor feature.
- PROFILE: intentionally constrained by the embedded profile and requires an adapter or generator facility.
- GAP: identified behavior requiring a later conformance stage.

## Requirement map

| SCXML area | Status | ESCXML evidence | Next action |
|---|---|---|---|
| Basic state hierarchy, compound states, initial configuration | SUPPORTED | hierarchical active configuration; initial child and generated initial-entry plans; Stage 22/24 tests | Map applicable IRP cases |
| Parallel states | SUPPORTED | simultaneous atomic configuration and global microsteps; Stage 11/12/23 tests | Map applicable IRP cases |
| Eventless transitions | SUPPORTED | stabilization loop and generated effective eventless selector table | Map applicable IRP cases |
| External/internal/targetless transitions | SUPPORTED | transition type metadata and generated exit/entry plans | Add focused transition-domain IRP mappings |
| Transition selection and conflict resolution | SUPPORTED | descendant preemption, document order, optional conflict bitmap; Stages 12/21 | Expand W3C conflict corpus |
| Entry/exit ordering | SUPPORTED | merged ordered workspace and generated termination exit order; Stages 11/38 | Expand ordering corpus |
| Internal vs external event queues | SUPPORTED | distinct queues; eventless/internal processing precedes next external macrostep | Add queue-order W3C mappings |
| Event descriptor / `_event` scope | SUPPORTED | structured ESCX_Event and neutral eventless scope; Stages 13/23/37 | Map metadata assertions |
| Event descriptor matching and wildcard matching | SUPPORTED | parent-prefix event map plus wildcard; Stage 14/43 | Map descriptor-prefix IRP tests |
| `raise` | SUPPORTED | executable block internal-event step; Stage 28 | Map IRP executable-content tests |
| `send`, delay, cancel | SUPPORTED | send requests, delayed timer integration, send IDs, cancel; Stages 7/31 | Map deterministic virtual-time equivalents |
| SCXML I/O processor targets | SUPPORTED/PROFILE | current session, internal, parent, invoke, session and custom transport descriptors; Stage 30/31 | Verify target URI/name mapping in generator |
| `onentry`, `onexit`, transition executable content | GENERATED | legacy and status callbacks plus ordered execution | W3C content tests should compile to generated callbacks |
| `assign`, script-like content | GENERATED | ESCX_EXECUTABLE_GENERATED callback | Generator/datamodel defines expression semantics |
| Conditional expressions | GENERATED | generated selector callback chooses transition | Datamodel-specific expression conformance remains generator responsibility |
| Datamodel early/late binding | SUPPORTED | ESCX_DATA_BINDING_EARLY/LATE; Stage 17 | Add state-local initialization mappings |
| System variables | SUPPORTED/PROFILE | system context and current event; Stage 29/37 | Generator maps SCXML names to fixed representation |
| `final` and `done.state` | SUPPORTED | completion detection/latch, done payload, interpreter termination; Stages 18/19/25 | Map completion corpus |
| `donedata` | GENERATED | ESCX_DoneDataFunction for final and invoked completion | Add complete payload W3C mappings |
| Shallow/deep history | SUPPORTED | generated history ranges, default content, deterministic restoration and validation; Stages 35/42 | Map history corpus |
| `invoke` lifecycle | SUPPORTED/PROFILE | initialization, deferred start, cancellation, completion, finalize, autoforward, event metadata; Stages 26/27/32/33/36/63/67/68/72/73 | External invoke types need adapters |
| `finalize` | SUPPORTED | finalize receives normalized child event before parent processing | Map invoke/finalize corpus |
| `autoforward` | SUPPORTED | external events forwarded to active invokes | Map invoke corpus |
| `error.execution` / `error.communication` | SUPPORTED | configurable platform error events and stable structured payload; Stages 34/40 | Map error corpus |
| Interpreter termination | SUPPORTED | top-level final exits complete configuration, cancels delayed work, stops session; Stage 25 | Map termination cases |
| XML parsing/schema validation | PROFILE | intentionally generator-side | Validate in generator conformance suite |
| Data model language (ECMAScript/XPath/minimal) | PROFILE | callbacks are compiled/generated outside runtime | Declare selected datamodel per generated application |
| Dynamic expression evaluation | PROFILE | no general runtime scripting engine | Generator must precompile supported expressions |
| Arbitrary remote I/O processor protocols | PROFILE | custom transport callback | Protocol adapters are platform integrations |

## W3C IRP mapping policy

The W3C IRP tests are self-checking state machines whose automated verdict is reaching a success or failure state. ESCXML should therefore map each applicable IRP test to a generated C machine plus a GoogleTest harness that starts it, drives required external/timer/invoke stimuli deterministically, and asserts successful final completion.

Do not treat an IRP test as covered merely because a unit test exercises a similar API. Each imported/mapped IRP case should record:

1. W3C test identifier.
2. Applicable processor/datamodel profile.
3. Generator transformation used.
4. Runtime regression test file.
5. PASS / PROFILE / GAP disposition.
6. If PROFILE or GAP, the exact unsupported normative behavior.

Manual IRP tests remain manual unless converted into an equivalent deterministic assertion without changing their observable requirement.

## Stage 44 gap register and priority

Stage 44 is deliberately documentation/test-mapping only. It does not alter macrostep code paths.

Priority for Stage 45+:

1. Build an explicit W3C IRP manifest and begin mapping core state/transition tests to GoogleTest.
2. Use failures from that manifest to drive runtime changes rather than adding speculative features.
3. First target core algorithm semantics: transition domain, configuration entry/exit ordering, event queue ordering, completion, and history.
4. Then cover executable content, errors, send/cancel, and invoke semantics.
5. Keep generator/datamodel-only requirements clearly separated from embedded-runtime gaps.

Performance rule: conformance metadata must remain build/test-time or generated ROM metadata. No Stage 44 facility introduces runtime string searches, XML parsing, heap use, or whole-machine scans into normal event dispatch.


### Stage 111 W3C assertion 310 adapter

A focused embedded-profile adapter compiles and executes the mandatory W3C 5.9 `In()` assertion against nested active states and inactive final states. It uses generated direct state IDs and `ESCX_StateMachineIsInState`, preserving constant-time bitset lookup. The manifest deliberately remains MAPPED until the official `test310.txml` artifact is vendored with provenance and transformed end to end. Stage 111 also repairs the Stage 110 fixture's XML entity and multiline expression grouping.

#### Stage 112 assertions 309 and 344

The C generator configures error event IDs whenever `error.execution` or `error.communication` is interned. Failed condition callbacks select no transition and publish a platform `error.execution` event on the internal queue. This preserves generated selector tables, fixed FIFO storage, and strict O(1) dispatch. Assertions 309 and 344 remain MAPPED pending official W3C artifact import.

##### Stage 113 assertions 144 and 421

A focused generated machine proves that consecutive `<raise>` operations append to the fixed internal FIFO in document order and that stabilization drains those events before returning control for external input. Generated raises use direct interned event IDs and `ESCX_StateMachineRaiseInternal`; the event loop and strict selector path are unchanged. Assertions remain MAPPED pending official W3C artifact import.

#### Stage 114 assertions 158 and 159

Generated executable blocks preserve document order and return immediately after a failed operation. When `error.execution` is configured, the runtime records and queues the platform error while allowing the enclosing SCXML algorithm to stabilize. Startup marks itself processing before initial entry, preventing recursive error-event consumption before the initial atomic state is active. The fixed FIFO and strict O(1) selector path are unchanged.

##### Stage 116 assertion 372

Generated compound and parallel descriptors carry interned `done.state.<id>` event IDs. Final onentry executes before completion publication. A completed top-level compound state publishes its completion event rather than terminating the interpreter; termination remains reserved for a direct top-level final state. The fixed internal FIFO and strict O(1) selector tables are unchanged.

##### Stage 117 assertion 570

The generator recursively marks completion-capable compound and parallel states. For a parallel, every non-history region must be completion-capable before `done.state.<parallel-id>` is interned and assigned to its descriptor. Runtime completion counters publish the parallel event only after all required regions are complete. No runtime hierarchy or string search is added.


##### Stage 118 assertion 294

A bounded generator adapter carries a context-owned tagged value from final-state donedata into the generated `done.state` event. The payload is evaluated after final onentry, has stable machine-context lifetime, and uses the existing fixed internal queue. No copying, heap allocation, runtime expression parsing, or state lookup is introduced.

#### Stage 118.1 corrective generator release

Generated transition entry plans now include the complete initial closure of compound and parallel targets. Generated exit plans exclude the transition domain itself. Stage 118 standalone execution no longer depends on a host log callback. Runtime transition-domain validation remains unchanged.


###### Stage 119 assertions 318 and 319

The ECMAScript generator now lowers bounded `_event.data` access through `ESCX_StateMachineGetCurrentEvent`. A neutral event scope maps null event data to tagged Undefined during initialization and eventless stabilization. While an event is being processed, `_event.data` reads the context-owned tagged payload from the current event descriptor. The generated self-checking fixture proves both scopes and retains a fail fallback. No payload copy, allocation, runtime expression parsing, or event-loop search is introduced.


######## Stage 120 assertions 321 and 323

The C generator now configures a stable bounded system context before startup and lowers `_sessionid` and `_name` through `ESCX_StateMachineGetSystemContext`. The standalone self-checking machine verifies both values are bound before initial eventless transition selection. IDs are fixed unsigned 16-bit generated identifiers, with session 1 reserved for the standalone generated instance and a deterministic nonzero machine-name identifier. No strings, allocation, runtime hashing, or dispatch scans are added.


######### Stage 121 assertions 325 and 329

Generated machines now bind a fixed descriptor table for the SCXML and internal I/O processors into the system context before startup. Bounded ECMAScript conditions can test `_ioprocessors` presence. The converter rejects assignments to `_sessionid`, `_name`, `_event`, and `_ioprocessors` with ESCX2394, enforcing immutable system variables at generation time. The table is generated ROM data; there is no allocation, lookup scan, or event-loop cost.

########## Stage 121.1 corrective assertions 321 and 323

The ECMAScript-visible `_sessionid` and `_name` values are immutable generated Strings, not numeric routing IDs. The converter handles bounded `typeof`, UTF-16 `.length`, and exact strict String equality. The internal numeric `ESCX_SystemContext` fields remain an implementation detail and do not define datamodel-visible values.

########### Stage 122 assertion 330

Generated adapters expose every SCXML Event field through the bounded tagged-value model: name, type, sendid, origin, origintype, invokeid, and data. A self-checking internal raised-event fixture validates exact name, `internal` type, SCXML event-processor origin type, and Undefined optional metadata. Generated ROM maps event IDs directly to UTF-16 names; fixed context buffers format present numeric send/invoke identifiers as Strings. No heap allocation or event-dispatch scan is introduced.


############ Stage 123 assertions 279 and 280

Self-checking generated C90 adapters verify early and late datamodel binding. The early adapter reads data owned by an unentered state from the initial state's onentry. The late adapter proves the same value is Undefined before entry, initialized before onentry, and not reinitialized on re-entry. Fixed initialization bits provide once-per-session behavior with no allocation or event-loop search. Assertions remain MAPPED pending official W3C artifact import.


############# Stage 124 assertions 504, 505, 506, and 533

A self-checking generated C90 adapter verifies external LCCA domains, legal internal compound-to-descendant transitions, invalid outside-target internal normalization, and atomic-source internal normalization. The analyzer and runtime validator now compute external domains from the least common proper compound ancestor. Internal eligibility requires a compound source and proper descendant targets. Assertions remain MAPPED pending official W3C artifact import.


############## Stage 125 assertions 387, 388, 579, and 580

A self-checking generated C90 adapter verifies unvisited history defaults, executable-content-before-entry ordering, visited shallow direct-child restoration, visited deep atomic-configuration restoration through three nested levels, and inactive history pseudo-states. Deep generated maps now use the complete recursive descendant closure sorted by depth and document order. Assertions remain MAPPED pending official W3C artifact import.


############### Stage 126 assertions 403, 404, 405, 406, 411, and 419

Three self-checking generated ANSI C90 adapters verify the optimal conflict-free transition set, descendant-over-ancestor preemption, retention of independent parallel transitions, global exit-before-content ordering, transition-content document order, entry-after-content ordering, activation-before-onentry, and the optimal eventless set before queued internal events. Multi-transition microsteps exposed that workspace sizing based on a single transition plan was insufficient; generated exit and entry buffers now use the complete explicit-state count as a safe fixed upper bound. Assertions remain MAPPED pending official W3C artifact import.


################ Stage 127 assertions 401, 402, 421, and 423

A self-checking generated C90 error fixture queues a raised internal event, reports error.execution from failed executable content, and queues an external event reentrantly. It proves FIFO internal processing, ordinary generated transition handling of the platform error event, complete internal draining, and deferred external processing. A generated machine with a bounded native invoke descriptor proves StartPendingInvokes runs after eventless/internal stability and before queued external events are consumed. A second build uses ESCX_QUEUE_SIZE=2 to retain small-processor coverage. Assertions remain MAPPED pending official W3C artifact import.


################# Stage 128 bounded generated invoke

Local source SCXML invokes are now generator-owned composition. Parent and child definitions are compiled together with fixed nested storage and generated invoke maps. Child top-level completion queues `done.invoke.<id>` on the parent internal FIFO, and stabilization drains completion events created while pending invokes start. HTTP and HTTPS invokes are explicitly outside the ESCXML profile and are rejected at generation time, along with all dynamic invoke source/type forms.


################## Stage 129 invoke hardening

Local generated child machines no longer assume that parent and child event IDs share a numeric namespace. Each invoke emits a ROM parent-to-child event map and performs one constant-time lookup before forwarding. Child top-level donedata is retained through interpreter shutdown and published on done.invoke. Cyclic local invoke graphs fail generation, same-owner invoke ranges remain contiguous and exact, and generated CMake uses target linkage rather than duplicate child compilation. HTTP/HTTPS and dynamic invoke forms remain outside the bounded profile.


################### Stage 130 W3C initial import

The first executable import batch covers assertions 355, 576, and 364. Each assertion-preserving transcription is stored separately from its adapted copy, has a provenance row and SHA-256 ledger, is generated through the production C backend, compiled as ANSI C90, and executed by the W3C JSON/JUnit harness. The manifest uses PASS-ADAPTED rather than PASS because sandbox policy prevented byte-exact retrieval of the upstream artifacts; external conformance publication requires replacement by verified upstream bytes.

#################### Stage 130.1 generated verdict correction

Generated main.c now uses a positive pass-state assertion only for conservative startup-autonomous verdict machines: both top-level pass and fail finals exist, and the initial active leaf or an ancestor has an unconditional eventless transition. Such executables return zero only when the latched top-level final is pass. Machines that may require an external event retain the negative fail-final check, so a valid waiting configuration is not reported as a failure. The runtime engine is unchanged.

##################### Stage 131 W3C entry and exit executable ordering

The second executable import batch adds assertion-preserving embedded transcriptions for tests 375, 376, 377, and 378. Generated self-checking C90 machines prove document-order execution across multiple onentry and onexit elements and preserve each handler's executable block ordering. All four are startup-autonomous and therefore use the Stage 130.1 positive pass-final verdict. They remain PASS-ADAPTED pending byte-exact upstream artifact verification.

###################### Stage 132 W3C completion events

The third executable import batch adds assertion-preserving embedded transcriptions for tests 372 and 570. Test 372 proves that final-state onentry completes before done.state publication. Test 570 proves that a parallel done.state event is published only after every non-history region reaches final. Both generated C90 executables require the top-level pass final. They remain PASS-ADAPTED pending byte-exact upstream artifact verification.

####################### Stage 133 termination and lifecycle

The fourth executable import batch adds assertion-preserving embedded transcriptions for tests 415 and 416. They prove that entering a top-level final latches the pass verdict, exits the complete active configuration in reverse document/depth order, clears active atomic state and queues, leaves the interpreter finished but not running, and retains the terminal final-state verdict after shutdown. Both remain PASS-ADAPTED pending byte-exact upstream artifact verification.

######################## Stage 134 W3C event descriptor matching

The fifth executable import batch adds assertion-preserving embedded transcriptions for tests 396 and 399. Test 396 proves exact event-name matching. Test 399 proves dotted descriptor-prefix matching and its priority over wildcard fallback. Both use generated event-parent closure and strict precomputed fast-dispatch tables, with no runtime string matching. They remain PASS-ADAPTED pending byte-exact upstream artifact verification.

######################### Stage 135 initial and targetless transitions

The sixth executable import batch adds assertion-preserving embedded transcriptions for tests 412 and 503. Test 412 proves parent onentry, initial-transition executable content, and child onentry ordering. Test 503 proves targetless transition content executes with empty exit and entry sets while the source configuration remains active. Both remain PASS-ADAPTED pending byte-exact upstream artifact verification.

########################## Stage 136 W3C history import

The seventh executable import batch adds assertion-preserving embedded transcriptions for tests 387, 388, 579, and 580. They prove unvisited history defaults, visited shallow restoration, default-transition content before target entry, and exclusion of history pseudo-states from active configuration. All remain PASS-ADAPTED pending byte-exact upstream artifact verification.


###### Stage 139 mandatory transition-domain batch

W3C mandatory assertions 504, 505, 506, and 533 are now imported as assertion-preserving embedded transcriptions and execute end to end through generated ANSI C90. The batch proves external LCCA handling, legal compound-state internal transitions, invalid internal transitions normalized as external, and internal transitions from atomic states treated as external. The deterministic harness reports 28 pass, 0 fail, 0 skip, and 0 error.

####### Stage 140 mandatory lifecycle completion batch

W3C mandatory assertions 407, 409, 413, and 417 are now imported as assertion-preserving embedded transcriptions and execute end to end through generated ANSI C90. The batch proves onexit execution, active-state removal after onexit, root initial configuration selection, and parallel completion publication. The deterministic harness reports 32 pass, 0 fail, 0 skip, and 0 error. No runtime or generator behavior changed.

#### Stage 141 mandatory internal-event and datamodel-context batch

Four assertion-preserving embedded transcriptions extend the executable registry: 144 (internal raise FIFO ordering), 310 (active-state `In()` predicate), 318 (current event name and donedata while processing), and 319 (unbound event data during initialization/eventless processing). All four are self-checking with pass/fail finals. They are PASS-ADAPTED, not verified upstream W3C artifacts. The engine and converter execution algorithms are unchanged, retaining ANSI C90 and fixed storage.

#### Stage 147 mandatory error-handling regression batch

Stage 147 adds `converter/tests/test_stage147.py`, an end-to-end generated ANSI C90
regression covering four mandatory assertions through three existing embedded
SCXML fixtures:

- 159: a failed executable-content callback aborts remaining actions in the block;
  the resulting datamodel value is 159, not 999.
- 344 (and the false-condition behavior of 309): a failed condition is treated
  as false, queues `error.execution`, and permits the error handler to reach
  the final state with the expected value 344.
- 401 and 402: queued internal events retain their ordering relative to the
  generated platform error event; the expected value is 12.

All three generated programs compiled with `gcc -std=c90 -pedantic-errors`
and returned zero in the Stage 147 local run. The tests inject failures using
client callbacks and assert observable state/data outcomes, rather than relying
on a generated main that would not supply those callbacks. These are
**MAPPED / regression-tested** assertions, **not official W3C PASS** results:
no upstream official test artifacts were modified, and no W3C registry PASS
status is claimed. No engine or converter production logic changed.

Run: `PYTHONPATH=converter python -m unittest converter.tests.test_stage147 -v`
