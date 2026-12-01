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

# for build that don't need generated from scxml use below
cmake -S . -B build-vs -G "Visual Studio 18 2026" -DESCX_BUILD_GENERATED=OFF


# run the converter
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend ir-json --output structural.ir.json


python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend analysis-json --output structural.analysis.json




# generate C code from an SCXML file
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend c --output generated --name structural

The C backend creates `generated/structural/` with the generated source/header, `main.c`, and a standalone `CMakeLists.txt`. Build it with:

```text
cmake -S generated/structural -B build-structural
cmake --build build-structural
```



## Build all generated machines

Every C conversion now refreshes `generated/CMakeLists.txt`. That aggregate project discovers each immediate generated machine subdirectory containing its own `CMakeLists.txt` and adds it to the build in sorted order. The main ESCXML project exports both `include/` and `generated/` as public include roots and builds the generated tree by default through `ESCX_BUILD_GENERATED`.

Generate one or more machines, then validate the runtime and all generated source together:

```text
python converter\escxmlc.py machine1.scxml --backend c --output generated --name machine1
python converter\escxmlc.py machine2.scxml --backend c --output generated --name machine2
cmake -S . -B build-vs -DESCX_BUILD_GENERATED=ON
cmake --build build-vs --config Debug
```

To build only the runtime and unit tests, use `-DESCX_BUILD_GENERATED=OFF`.

#Convert some samples
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage88_late_binding.scxml --backend c --output generated --name late_binding
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage87_datamodel_in.scxml --backend c --output generated --name datamodel_in
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend c --output generated --name structural
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage89_initial_transition_content.scxml --backend c --output generated --name initial_transition


python converter\escxmlc.py converter\tests\fixtures\stage91_eventless_fallback.scxml --backend c --output generated --name eventless_fallback

python converter\escxmlc.py converter\tests\fixtures\stage91_guard_fallback.scxml --backend c --output generated --name guard_fallback
python converter\escxmlc.py converter\tests\fixtures\stage94_semantic_validation.scxml --backend c --output generated --name stage94_semantic_validation
python converter\escxmlc.py converter\tests\fixtures\stage95_limits.scxml --backend c --output generated --name stage95_limits

python converter\escxmlc.py converter\tests\fixtures\stage96_ecmascript.scxml --backend c --output generated --name ecmascript96

python converter\escxmlc.py converter\tests\fixtures\stage97_ecmascript.scxml --backend c --output generated --name ecmascript97


python converter\escxmlc.py converter\tests\fixtures\stage98_typed_numeric.scxml --backend c --output generated --name ecmascript98

python converter\escxmlc.py converter\tests\fixtures\stage99_number.scxml --backend c --output generated --name stage99_number


### v0.94.1 Stage 92 transition-selection conformance coverage

Added four native generated-C90 conformance regressions for source-state priority, document order across event descriptors, failed-guard prefix fallback, and simultaneous nonconflicting transitions in parallel regions. All run with strict O(1) metadata configured. These are local semantic tests, not imported official W3C IRP PASS verdicts.


### v0.95.0 Stage 93: SCXML prefix wildcard event descriptors

The C backend normalizes transition descriptors ending in `.*` into their prefix event key before generating fixed ROM lookup tables. Raised and sent event names are not normalized. Tests compile/link/run strict C90 machines for matching, unrelated events, and guard fallback to `*`. Official W3C IRP status remains MAPPED pending imported test execution.


### v0.96.0 Stage 94 semantic validation

The front end rejects unsupported invoke, donedata, foreach, and script semantics instead of silently dropping them. It validates SCXML version, single-target initial configurations, direct-child initial targets, and history defaults. Generate a standalone C90 machine and main.c with:

```powershell
python converter\escxmlc.py converter\tests\fixtures\stage94_semantic_validation.scxml --backend c --output generated --name stage94_semantic_validation
cmake -S . -B build-vs -DESCX_BUILD_GENERATED=ON
cmake --build build-vs --config Debug
.\build-vs\generated\stage94_semantic_validation\Debug\stage94_semantic_validation.exe
```

This is fail-closed validation, not implementation of rejected features. Official W3C IRP dispositions remain unchanged.


### v0.97.0 Stage 95: generated C ABI bounds validation

The C backend now rejects state/event counts, 8-bit transition document-order overflow, 16-bit plan/selector counts, oversized plans and history maps before emitting truncated runtime metadata. The positive `converter/tests/fixtures/stage95_limits.scxml` generates a standalone ANSI C90 `main.c`.

```powershell
python converter\escxmlc.py converter\tests\fixtures\stage95_limits.scxml --backend c --output generated --name stage95_limits
cmake -S . -B build-vs -DESCX_BUILD_GENERATED=ON
cmake --build build-vs --config Debug
```

This is local generator validation, not an official W3C IRP PASS.
