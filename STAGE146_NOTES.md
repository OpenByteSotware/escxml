# Stage 146: numeric-ID tagged external dispatch

The ECMAScript `ESCX_EXTV_name(...)` syntax now generates numeric IDs rather than
requiring a separately linked C function per name. Generated `ESCX_ExternalFunctions.h`
contains `#define ESCX_EXTV_name_ID <id>U`. IDs are assigned in first-use order
and must be treated as generated ABI values (regenerate client bindings whenever
SCXML changes). The legacy numeric-only `ESCX_EXT_name(...)` API remains unchanged.

Client setup (before starting the machine):

```c
static ESCX_Value dispatch(ESCX_UINT16_T id, const ESCX_Value *args,
                           ESCX_BYTE_T count, void *client)
{
    (void)client;
    switch (id) {
    case ESCX_EXTV_mix_ID:
        if (count != 4U) return ESCX_ValueUndefined();
        return ESCX_ValueNumber(ESCX_ValueToNumber(args[2]));
    default:
        return ESCX_ValueUndefined();
    }
}
/* After zero-initializing the generated Context: */
context.external_function = dispatch;
```

The generated context stores one callback pointer. The engine helper
`ESCX_ExternalFunctionCall` checks the pointer and bounded argument count, then
invokes it directly. The generated wrapper has a fixed eight-element local array.
There is no string lookup, dynamic allocation, or scan over registered functions.
Dispatch overhead is O(1) for at most eight arguments; actual client callback
work and nested expressions are not guaranteed O(1). No concurrency is created.

**Compatibility:** Generated Context ABI changes: initialize the new callback
field for each context, including nested/invoked contexts. Missing callbacks
produce an undefined value. Existing Stage 145 clients implementing
`ESCX_EXTV_name` functions must migrate to the ID callback. String return views
must remain valid until copied by generated assignment logic.

**Limitation:** C90 does not specify evaluation order of multiple function
arguments. Side-effecting nested external calls should not be used until
explicit sequencing is implemented by the converter.
