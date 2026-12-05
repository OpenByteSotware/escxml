# ESCXML C client API guide

**Baseline:** ESCXML v1.47.0, Stage 147. **Language:** ANSI C89/C90. This guide documents the *actual* runtime declarations in `include/StateMachine.h` and the generated API for the accompanying `ESCXML_Client_Example.scxml`.

## 1. Files and workflow

- `ESCXML_Client_Example.scxml`: example state chart (`idle` -> `running` -> `done`).
- `ESCXML_Client_Example.c`: complete client, including initialization, start, two ways to send events, and shutdown.
- The converter generates `client_demo_machine.h`, `client_demo_machine.c`, and a sample `main.c`. **Do not compile the generated `main.c` alongside your own application `main()`**.

From the ESCXML repository root:

```sh
python converter/escxmlc.py ESCXML_Client_Example.scxml -o generated --backend c
```

The output is `generated/ESCXML_Client_Example/`. Add its generated machine `.c` file and the ESCXML runtime `.c` files to the application build, and add `include/` plus the generated directory to include paths.

For a Linux GCC quick test:

```sh
gcc -std=c90 -pedantic-errors -Iinclude -Igenerated/ESCXML_Client_Example \
  ESCXML_Client_Example.c generated/ESCXML_Client_Example/client_demo_machine.c \
  src/StateMachine.c src/StateMachineEventQueue.c src/AssertHandler.c -o escxml_demo
./escxml_demo
```

Use the equivalent sources/includes in Visual Studio, Green Hills, or your embedded build system.

## 2. Client lifecycle: create, initialize, start, send, stop

There is **no heap-allocating `create()` function**. Allocate one machine, one generated storage object, and one generated context object per instance. All three must remain alive while the machine runs.

```c
ESCX_StateMachine machine;
client_demo_Storage storage;
client_demo_Context context;
ESCX_ProcessStatus status;

context.user_context = (void*)0;
context.machine = (ESCX_StateMachine*)0;
context.external_function = (ESCX_ExternalFunctionCallback)0;
context.condition = (client_demo_ConditionCallback)0;
context.execute = (client_demo_ExecutableCallback)0;

status = client_demo_initialize(&machine, &storage, &context);
if (status != ESCX_STATUS_PROCESSED) { /* handle error */ }
status = ESCX_StateMachineStart(&machine);
if (status != ESCX_STATUS_PROCESSED) { /* handle error */ }

/* Send events here. */
ESCX_StateMachineStop(&machine);
```

`client_demo_initialize()` is generated for **this** SCXML machine. Its name, types, and event IDs are machine-specific. The generic lower-level `ESCX_StateMachineInit()` exists, but normal converter clients should prefer the generated initializer because it installs the generated machine definition and fixed storage.

`ESCX_StateMachineStart()` enters the initial configuration and processes the initial stabilization. `ESCX_StateMachineStop()` shuts down the running interpreter and clears its runtime queues and active configuration; it returns `void`. Stop does not free client-owned storage. Do not send events after stopping unless the machine has been correctly restarted/reinitialized.

## 3. Sending events without data

```c
ESCX_ProcessStatus status;
status = ESCX_StateMachineSend(&machine, CLIENT_DEMO_EVENT_START, (void*)0);
if (status != ESCX_STATUS_PROCESSED) { /* handle error */ }
```

The event IDs come from `client_demo_machine.h`, not from string comparisons at runtime. In this example they are `CLIENT_DEMO_EVENT_START`, `CLIENT_DEMO_EVENT_SAMPLE`, and `CLIENT_DEMO_EVENT_STOP`.

## 4. Sending events with data

The third argument to `ESCX_StateMachineSend()` is an application-owned **`void*` payload**. The runtime queues a pointer, **not a deep copy** of your structure.

```c
typedef struct ClientPayload {
    unsigned int sample_number;
    double temperature;
} ClientPayload;

ClientPayload payload;
payload.sample_number = 17U;
payload.temperature = 23.5;
status = ESCX_StateMachineSend(&machine, CLIENT_DEMO_EVENT_SAMPLE, &payload);
```

**Lifetime and type rules:** The client owns the pointed-to object. Keep it valid until the event has finished processing, including any deferred processing. A stack object is safe for the synchronous call shown here only while the engine does not retain it beyond that call. Do not pass pointers to short-lived buffers for queued or delayed work. ESCXML does not infer the C payload type from SCXML; both producer and consuming application callback must agree on the structure. The example SCXML routes the `sample` event but does not dereference the C structure in an SCXML expression.

## 5. Sending a fully described external event

`ESCX_StateMachineSendEvent()` accepts `const ESCX_Event*` with event metadata:

```c
ESCX_Event event;
event.name_id = CLIENT_DEMO_EVENT_SAMPLE;
event.type = ESCX_EVENT_TYPE_EXTERNAL;
event.origin_type = ESCX_EVENT_ORIGIN_PLATFORM;
event.invoke_id = ESCX_NO_INVOKE;
event.send_id = ESCX_NO_SEND_ID;
event.data = &payload; /* or (void*)0 */
status = ESCX_StateMachineSendEvent(&machine, &event);
```

Prefer `ESCX_StateMachineSend()` for ordinary application events. Use `SendEvent()` when explicit origin/type metadata is needed.

## 6. Client API reference

The following are declarations from `include/StateMachine.h`. The advanced configuration calls are optional and depend on generated machine features and fixed storage.

| Category | API | Purpose |
|---|---|---|
| Create/init | `ESCX_StateMachineInit(...)` | Low-level initialization with definition, client instance, active bits, history and timer callbacks. Usually use generated `*_initialize()` instead. |
| Start | `ESCX_StateMachineStart(machine)` | Start initial configuration and stabilize. |
| Stop/shutdown | `ESCX_StateMachineStop(machine)` | Stop and clear active/queued runtime state. |
| Send, no data | `ESCX_StateMachineSend(machine, event_id, NULL)` | External event, no payload. |
| Send, with data | `ESCX_StateMachineSend(machine, event_id, payload)` | External event, borrowed `void*` payload. |
| Send, full metadata | `ESCX_StateMachineSendEvent(machine, &event)` | External event with `ESCX_Event` fields. |
| Internal event | `ESCX_StateMachineRaiseInternal(machine, event_id, payload)` | Queue an internal event, not a substitute for normal external client send. |
| Internal full metadata | `ESCX_StateMachineRaiseEvent(machine, &event)` | Queue an explicitly described internal event. |
| Inspect current event | `ESCX_StateMachineGetCurrentEvent(machine)` | Inspect current event while processing; pointer is runtime-owned. |
| Inspect last macrostep | `ESCX_StateMachineGetLastMacrostepResult(machine)` | Retrieve last macrostep result. |
| Configure profile | `ESCX_StateMachineConfigureRuntimeProfile(machine, profile)` | Select supported runtime profile. |
| Configure event matching | `ESCX_StateMachineConfigureEventMatching(...)` | Supply event matching tables/settings. |
| Configure datamodel binding | `ESCX_StateMachineConfigureDataBinding(...)` | Configure early/late data initialization. |
| Configure history | `ESCX_StateMachineConfigureHistoryMap(...)` | Install generated history map. |
| Configure completion | `ESCX_StateMachineConfigureCompletionStorage(...)` | Provide fixed completion bits. |
| Configure fast dispatch | `ESCX_StateMachineConfigureFastDispatch(...)` | Install generated fast dispatch tables. |
| Configure system context | `ESCX_StateMachineConfigureSystemContext(...)` | Supply SCXML system context. |
| Read system context | `ESCX_StateMachineGetSystemContext(machine)` | Access configured system context. |
| Configure errors | `ESCX_StateMachineConfigureErrorEvents(...)` | Map error events. |
| Inspect errors | `ESCX_StateMachineGetLastError(machine)` | Read error category. |
| Inspect error status | `ESCX_StateMachineGetLastErrorStatus(machine)` | Read underlying error status. |
| Inspect error payload | `ESCX_StateMachineGetLastErrorData(machine)` | Read last error details. |
| Clear errors | `ESCX_StateMachineClearError(machine)` | Clear last error. |
| Report errors | `ESCX_StateMachineReportError(...)` | Inject a runtime error, used by generated strict missing-callback handling. |

Other specialized send/invoke/timer functions exist in `StateMachine.h`; inspect that header when integrating delayed sends, invocation, or timers. The simple application lifecycle above does not require them.

### Status checking

The examples check `status == ESCX_STATUS_PROCESSED` after initialization, start, and send. Other statuses include invalid arguments/events, not running, and queue full. **Never assume a successful build or executable exit code proves a transition was taken.** For conformance tests, use `--explicit-final pass` with an SCXML `pass` final state; ordinary long-running application machines should not use that option.

## 7. Optional client callback for external ECMAScript functions

For charts using `ESCX_EXTV_*` expressions, set the generated context callback **before** starting:

```c
/* Signature from StateMachine.h: */
/* ESCX_Value callback(ESCX_UINT16_T id, const ESCX_Value *args,
                      ESCX_BYTE_T count, void *client_context); */
context.user_context = &application;
context.external_function = my_external_function;
```

The generated `ESCX_ExternalFunctions.h` supplies function ID constants. A missing callback is diagnosed as `ESCX_ERROR_EXECUTION` / `ESCX_STATUS_CALLBACK_FAILED` in Stage 147. No callback is needed for the accompanying SCXML example.

## 8. End-to-end example behavior

1. `client_demo_initialize()` configures the generated machine.
2. `ESCX_StateMachineStart()` enters `idle`.
3. `CLIENT_DEMO_EVENT_START` transitions to `running`.
4. `CLIENT_DEMO_EVENT_SAMPLE` is sent with a C payload, and then through the full `ESCX_Event` API. Both are handled as `sample` transitions in `running`.
5. `CLIENT_DEMO_EVENT_STOP` transitions to final `done`.
6. `ESCX_StateMachineStop()` cleans up runtime state.

**Validation:** The supplied `ESCXML_Client_Example.c` was compiled against Stage 147 generated code and runtime using `gcc -std=c90 -pedantic-errors`, then executed successfully with exit code `0`.
