# Stage 144: externally implemented ECMAScript numeric functions

This update is based on the uploaded ESCXML.c ZIP archive, not earlier archives.

For the `ecmascript` datamodel, expressions may call a host-implemented numeric function named `ESCX_EXT_<identifier>`. For example:

```xml
<script>result = ESCX_EXT_double(21) + 1;</script>
```

Provide a separately compiled C implementation, such as:

```c
double ESCX_EXT_double(double value) { return value * 2.0; }
```

The converter emits an ANSI C90 `extern double ESCX_EXT_double(double);` declaration in the generated machine source. Link the implementation with the generated machine. Functions are not embedded in SCXML and the runtime does not allocate memory or load dynamic libraries.

## Deliberate boundaries

- Numeric `double` arguments and return values only; up to eight positional arguments.
- Argument expressions are bounded scalar arithmetic without nested calls, property access, strings, or dynamic constructs.
- Unknown functions without the reserved `ESCX_EXT_` prefix remain rejected.
- Conflicting arities for the same external symbol are rejected.
- C linkage must be used for a C++ host implementation (`extern "C"`).
- Host implementations are responsible for determinism, reentrancy, and any application-side synchronization. This is a link-time extension, not a full ECMAScript interpreter.
- Unsupported expression contexts remain rejected; this stage focuses on generated C numeric expressions.

## Validation

- Four focused converter tests pass.
- Generated machine source compiles with `gcc -std=c90`.
- Broad converter suite: 169 tests, 4 failures and 4 errors, including tests requiring generated fixtures absent from the uploaded archive. See stage144_tests.log outside this archive for details.
