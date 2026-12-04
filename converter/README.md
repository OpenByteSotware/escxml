# ESCXML converter

Stage 81 introduces a Python 3, standard-library-only SCXML front end and a language-neutral, versioned IR.

## Architecture

```text
SCXML XML -> parser -> validation -> normalized IR -> backend
                                                  |-> C (Stage 82)
                                                  |-> C++
                                                  |-> Go
                                                  |-> Python engine
                                                  `-> future targets
```

The parser and semantic model contain no C-specific names, integer widths, macros, or runtime table layouts. Target backends implement `escxml.backends.base.Backend` and receive the same validated `Machine` IR. `ir-json` is the Stage 81 reference backend and deterministic regression format. The `c` backend is registered as the current production direction but intentionally rejects emission until Stage 82.

## Run

```sh
python3 converter/escxmlc.py input.scxml --backend ir-json -o machine.ir.json
python3 -m unittest discover -s converter/tests -p "test_*.py"
```

## Stage 81 coverage

The parser preserves state hierarchy and order, anonymous IDs, transitions, event descriptors, conditions, executable-content trees, initial transitions, shallow/deep history, source locations, namespace, datamodel, and binding. Validation currently covers malformed XML, root/namespace checks, duplicate IDs, unresolved targets, transition types, final-state structure, parallel children, history types, and initial-transition shape.

Stage 82 will add language-neutral semantic analysis products such as transition domains, entry/exit sets, event internment, conflict/preemption relations, and storage requirements, then let the C backend lower those products into ESCXML v0.84 runtime tables.


## Stage 82 semantic analysis and initial C lowering

`analysis-json` adds deterministic flattened states, resolved target indexes, effective internal/external transition classification, transition domains, ordered conservative entry/exit sets, conflict/preemption relations, interned events, and target-independent storage requirements. The C backend now emits C90 headers/sources containing stable state/event IDs and exact caller-owned storage dimensions. Full runtime descriptor/table emission is deliberately deferred to Stage 83 after these shared analysis products are exercised against structural W3C fixtures.

```sh
python3 converter/escxmlc.py machine.scxml --backend analysis-json -o machine.analysis.json
python3 converter/escxmlc.py machine.scxml --backend c -o generated --name machine
```

### Stage 83 executable lowering

C generation now produces a target-facing `escxml.generated-ir` JSON file. Literal raise operations become direct runtime calls. Conditions and datamodel-dependent executable nodes receive stable operation IDs and use generated condition/execute callbacks in the machine context. Generated files remain ANSI C90 and contain no expression-language interpreter.


### Stage 85 executable content

Supported lowering now includes `assign`, `log`, `if`/`elseif`/`else`, literal `send`, and literal `cancel`. Assignments and logs are datamodel operations in generated IR. Conditional branches preserve document order and short-circuit after the first enabled branch. Literal send requests support `#_internal`, `#_parent`, and the current SCXML session, numeric send IDs, and integer `ms`/`s` delays. Dynamic expressions are retained as typed callback operations.


### Stage 86 W3C event matching

Dotted event descriptors are closed over their prefix hierarchy. For example, `error.platform.network` generates `error`, `error.platform`, and `error.platform.network` with fixed parent IDs. The strict fast-dispatch table is generated from effective SCXML lookup, including state ancestry, event prefix ancestry, wildcard fallback, and inherited eventless selectors. No runtime string matching is introduced.


#### Stage 89 initial transition executable content

Explicit `<initial><transition>` executable content is lowered through the generated C90 action path and wired to the runtime state descriptor.


##### Stage 90 history default executable content

Executable content on a history default transition is emitted as ANSI C90 and wired to `ESCX_StateDescriptor.history_default_action`. The action executes only when the history slot has not been visited, before the generated default target plan is entered.


#### Stage 91 generated guard fallback

Precomputed C90 selectors try document-ordered candidates on each state, then ancestor states, without runtime hierarchy searches.


#### Stage 92 focused generated-C conformance

`python3 -m unittest -v converter.tests.test_stage92` compiles and runs four generated ANSI C90 machines against the embedded runtime, checking selector priority, prefix/wildcard fallback, descendant preemption, and parallel nonconflicting targetless transitions.


#### Stage 93 prefix wildcard matching

`event="alarm.*"` is compiled to the `alarm` prefix descriptor and matches `alarm.network` and deeper descendants. This is a generator-time rewrite; the runtime still uses fixed indexed lookup. Test with `python3 -m unittest -v converter.tests.test_stage93`.


#### Stage 94 fail-closed semantic validation

Unsupported invoke/donedata/foreach/script constructs, non-1.0 versions, unsupported initial configurations, and malformed history defaults now report ESCX1094-ESCX1099 diagnostics. The positive `tests/fixtures/stage94_semantic_validation.scxml` generates ANSI C90, main.c and CMakeLists.txt.


#### Stage 95 ABI safety

The C backend fails with ESCX1195 instead of silently narrowing generated state/event IDs, document order, plan lengths, selector counts or history metadata. Run `python3 -m unittest -v converter.tests.test_stage95`.

##### Stage 113 W3C raise ordering

Generated `<raise>` content uses direct interned IDs and the fixed internal FIFO. The Stage 113 native ANSI C90 adapter covers W3C assertions 144 and 421 while preserving strict O(1) selector dispatch.

##### Stage 114 executable failure ordering

Generated C90 action functions stop at the first failed operation. Runtime startup defers queued `error.execution` handling until initial entry has produced a complete active configuration.

###### Stage 115 generated executable verdict

When the source has a top-level `<final id="fail">`, generated `main.c` checks the latched terminal state after `ESCX_StateMachineStart()` and returns 1 for fail, 0 otherwise. Machines without that exact final state emit no verdict check.

######## Stage 116 generated done.state events

The C backend interns `done.state.<id>` and configures the owning compound or parallel state descriptor whenever it has a direct final child.

######### Stage 117 parallel done.state generation

Parallel completion events are generated only when all non-history regions can complete, providing the ROM descriptor needed by the fixed runtime completion counters.


########## Stage 118 bounded donedata

Final states may use `<donedata><content expr="variable"/></donedata>` in the ECMAScript tagged-value profile. The generated callback publishes a stable pointer to the context-owned `ESCX_Value`; unsupported donedata shapes fail with ESCX2294.

########### Stage 118.1 transition-plan corrective update

Transition entry plans recursively include compound initial descendants and all parallel regions. Exit plans contain descendants of the transition domain, not the domain itself. This satisfies strict runtime transition-domain validation without weakening engine checks.


############ Stage 119 bounded `_event.data` scope

Generated ECMAScript conditions may compare `_event.data` as a tagged value. Null current-event data is exposed as Undefined; an active event exposes its context-owned `ESCX_Value` payload.


############# Stage 120 generated system context

Generated standalone machines configure a stable session ID and deterministic nonzero machine-name ID before start. Bounded ECMAScript conditions may read `_sessionid` and `_name` as tagged numeric identifiers.


############## Stage 121 I/O processors and immutable system variables

Generated standalone machines bind a fixed SCXML/internal I/O processor descriptor table. Assignments to `_sessionid`, `_name`, `_event`, or `_ioprocessors` fail generation with ESCX2394.

############### Stage 121.1 W3C system String correction

`_sessionid` is exposed as the immutable String `"1"` for the generated standalone session, and `_name` is the exact SCXML `name` attribute. Bounded conditions support `typeof`, `.length`, and tagged UTF-16 strict equality for these system variables. Numeric system-context IDs remain available only to the engine for compact routing.

################ Stage 122 bounded `_event` metadata

Generated ECMAScript guards can read all seven SCXML Event fields. Name/type/origintype are immutable generated Strings, sendid/invokeid are fixed-buffer decimal Strings when present, and absent origin or identifiers are Undefined. Event data retains its tagged payload.


################# Stage 123 W3C datamodel binding

Generated adapters cover assertions 279 and 280. Early binding initializes state-local data for the complete document before first onentry. Late binding leaves unentered state-local data Undefined, initializes it immediately before the state first becomes active, and retains mutations across later re-entry in the same interpreter session. Tagged variable-to-variable assignment now preserves Number, Boolean, Null, and Undefined tags while copying String values into destination-owned fixed storage.


################## Stage 124 W3C transition domains

Generated adapters cover assertions 504, 505, 506, and 533. External domains now use the least common proper compound ancestor, so external self and source-to-descendant transitions exit and re-enter their source. Internal semantics require a compound source and proper descendant targets; atomic, self-targeting, and outside-target internal declarations normalize to external. Generated domain maps and runtime validation use the same rules.


################### Stage 125 W3C history conformance

Generated adapters cover assertions 387, 388, 579, and 580. Shallow history maps exactly the owner's direct non-history children. Deep history maps the complete recursive non-history descendant closure in depth/document order, including descendants beyond two levels and configurations beneath parallel ancestors. Default history executable content runs before default target entry, visited configurations restore deterministically, and history pseudo-states never become active.


#################### Stage 126 W3C optimal sets and microstep ordering

Generated C90 adapters cover assertions 403, 404, 405, 406, 411, and 419. Descendant transitions preempt conflicting ancestors while independent parallel-region transitions remain selected. The runtime merges all selected exits before transition content, sorts content by document order, and performs entries afterward with active bits set before onentry. Eventless optimal sets execute before the internal FIFO. Generated microstep workspaces now use a full machine-state upper bound so simultaneous parallel plans cannot overflow storage sized from a single transition. Runtime dispatch remains strict generated-table O(1) per active atomic-state lookup, with fixed compile-time-bounded conflict/preemption work and no allocation.


##################### Stage 127 W3C error and queue semantics

Generated/native ANSI C90 adapters cover assertions 401, 402, 421, and 423. Platform error events are published on the fixed internal FIFO, retain platform type/origin metadata, and are selected through the ordinary generated dispatch path. Eventless stabilization and all internal events complete before a queued external event. A bounded invoke adapter proves pending invokes start after internal stability and before queued external processing. The same semantics pass with ESCX_QUEUE_SIZE=2; no allocation, lookup scan, or dispatch-path complexity was added.


###################### Stage 128 bounded generated invoke

The C generator accepts bounded local `<invoke id="..." src="child.scxml">` elements for the SCXML processor. It recursively generates the child machine, embeds child machine/context/storage and invoke instances in caller-owned parent storage, emits fixed invoke descriptors and state ranges, starts children after parent stabilization, cancels them on owner exit, optionally autoforwards external events, and publishes `done.invoke.<id>` when a child reaches a top-level final state. HTTP/HTTPS, srcexpr/typeexpr, inline content, dynamic IDs, and non-SCXML invoke types fail closed with ESCX2494. No allocator, filesystem access, URI retrieval, or runtime machine discovery is added.


####################### Stage 129 invoke hardening

Generated local SCXML invokes now use a fixed parent-event-to-child-event ID remap for autoforward and named invoke delivery, preventing unrelated independently interned numeric IDs from being delivered to the child. Unmapped event names are ignored without runtime string matching. Child top-level final donedata is latched in the child machine and propagated as the done.invoke payload. Recursive local invoke generation tracks canonical source paths and rejects direct or indirect cycles with ESCX2594. Multiple invokes owned by one state retain the first contiguous descriptor index and correct count. Generated CMake links the generated child library instead of compiling the child source into the parent target a second time.

######################## Stage 131 W3C entry/exit ordering import

The executable W3C harness now includes adapted tests 375-378 for ordered multiple onentry and onexit handlers. Each generated standalone executable requires the final pass state and is built through the production C backend as ANSI C90.

######################### Stage 132 W3C completion import

The executable W3C harness now includes adapted tests 372 and 570 for final onentry/done.state ordering and complete parallel-region finalization. Both are generated through the production C backend and use positive pass-final verdicts.

########################## Stage 133 W3C termination lifecycle

The executable W3C harness now includes adapted tests 415 and 416. Generated positive-verdict executables cover top-level-final termination, complete-configuration exit, finished/not-running lifecycle status, queue cleanup, and retained final-state verdict.

########################### Stage 134 W3C event matching import

The executable W3C harness now includes adapted tests 396 and 399 for exact event-name matching, dotted descriptor-prefix matching, and wildcard fallback priority. The generated ANSI C90 machines use ROM event-parent links and strict fast-dispatch selectors.

############################ Stage 135 W3C transition semantics import

The executable W3C harness now includes adapted tests 412 and 503 for initial-transition executable ordering and targetless transitions with no state exit or entry. Generated targetless descriptors use ESCX_NO_PLAN for both plans.

############################# Stage 136 W3C history import

The executable W3C harness now includes adapted tests 387, 388, 579, and 580. Generated C90 machines exercise history ROM maps, fixed caller-owned history storage, default actions, restoration, and inactive pseudo-state semantics.

### Stage 141 mandatory assertion adapters

The generated C90 harness includes assertion-preserving transcriptions for tests 144, 310, 318, and 319. Each has a reachable fail fallback and passes via the production generator. No runtime algorithm changes were needed. These are PASS-ADAPTED, not byte-exact W3C test artifacts.


## Stage 147: strict missing external-function callback diagnostic

Generated tagged external calls now detect a null `external_function` callback before dispatch. The generated machine reports `ESCX_ERROR_EXECUTION` with cause `ESCX_STATUS_CALLBACK_FAILED` through `ESCX_StateMachineReportError`, then returns `Undefined` as the bounded expression value. This preserves allocation-free C90 execution while preventing an unconfigured host callback from failing silently. Generated contexts retain their owning `ESCX_StateMachine*`; initialization sets it automatically, including invoked child machines.
