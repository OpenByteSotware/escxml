# ESCXML: Embedded SCXML Engine

**No JavaScript interpreter. No dynamic memory allocation. ANSI C. Designed for embedded systems.**

ESCXML is a lightweight, high-performance state machine engine designed for embedded systems, particularly microcontrollers and processors with limited memory and CPU resources.

The project includes a Python-based converter that transforms W3C SCXML (State Chart XML) documents into generated ANSI C (C89/C90) source code. The generated state machine runs using the ESCXML runtime without requiring an XML parser or JavaScript interpreter on the target device.

**Language support:**
- **ANSI C (C89/C90):** Current target language.
- **Additional languages:** Planned for future releases.

## W3C SCXML Conformance

ESCXML aims to implement the mandatory requirements of the **W3C SCXML 1.0 specification** while retaining the resource constraints of embedded systems.

The project includes conformance tests for the converter, generated C code, and runtime engine. The currently implemented test cases pass; this does not imply that every W3C SCXML requirement has been implemented or verified.

See [`conformance/test/`](conformance/test/) for the test resources.

## Designed for Embedded Systems

ESCXML targets resource-constrained processors but can also run on larger embedded systems and desktop development environments.

Key characteristics include:

- **ANSI C89/C90 compatibility** for a broad range of embedded toolchains.
- **Fixed-size storage** without dynamic memory allocation in the runtime.
- **Low memory overhead** suitable for constrained devices.
- **Predictable execution** using tables and precomputed execution plans.
- **Portable architecture** across microcontrollers and general-purpose platforms.
- **Native expression execution** without a JavaScript interpreter.
- **Application-controlled scheduling** for event delivery and concurrency.

## SCXML-to-C Conversion

The Python converter transforms an SCXML document into C source code that uses ESCXML runtime macros, functions, and generated state-machine data structures.

```text
     SCXML State Machine
          (.scxml)
             |
             v
     Python SCXML Converter
             |
             v
      Generated ANSI C
             |
             v
       ESCXML Runtime
             |
             v
     Embedded Application
```

### SCXML Is the Source of Truth

**The SCXML document is the authoritative source for the state machine.**

Manual changes to generated C files are discouraged because regenerating the code will overwrite them. Make state-machine changes in the SCXML document and regenerate the output.

Implement application-specific functionality through supported client callbacks instead of editing generated code. This keeps application code separate from the generated state machine.

## High-Performance State Machine Execution

ESCXML minimizes runtime work through generated and precomputed structures such as:

- State lookup tables
- Event lookup tables
- Transition tables
- State entry and exit plans
- Execution metadata

### Constant-Time-Oriented Design

ESCXML targets **O(1) operations wherever practical** by avoiding repeated searches through the full state-machine hierarchy during normal event processing.

Individual lookups can be O(1), but processing a complete event is **not universally O(1)**: the work also depends on the transitions selected, states entered or exited, and executable actions performed.

This design reduces CPU overhead and helps make execution costs predictable for embedded applications.

### Initialization Performance

Some startup preparation has **O(n) complexity**, where `n` is the number of states or other generated elements involved. This is an intentional tradeoff: perform setup work once to reduce overhead during repeated event processing.

## Native ECMAScript Conversion

Rather than interpreting JavaScript at runtime, the converter translates **supported ECMAScript expressions and operations** into native C code.

For example:

```xml
<transition cond="counter &gt; 10" target="nextState"/>
```

The generated implementation can evaluate the corresponding condition directly in C.

Benefits include:

- No JavaScript interpreter or virtual machine on the target.
- Reduced runtime memory requirements.
- No interpreter initialization overhead.
- Native execution of supported expressions.
- Lower expression-evaluation overhead.

Not every ECMAScript construct can be represented directly in ANSI C. Unsupported constructs should be reported explicitly rather than silently translated into different behavior.

### Client-Implemented Functions

State machines can invoke application-defined functions through the supported client callback interface. The application supplies implementations for hardware interaction, services, and other domain-specific operations without modifying the runtime or generated state-machine source.

## Event-Driven Execution Architecture

For most embedded applications, use an application event loop or worker thread to retrieve queued events and deliver them to the state machine.

```text
      Hardware / Application
               |
               v
        Interrupt / Task
               |
               v
           Event Queue
               |
               v
       Application Event Loop
               |
               v
        ESCXML State Machine
               |
               v
        Client Callbacks
               |
               v
       Application / Hardware
```

A typical integration follows these steps:

1. Receive events from hardware or application components.
2. Enqueue the events using an appropriate queue.
3. Retrieve events in the application event loop.
4. Deliver each event to the ESCXML state machine.
5. Let the state machine process transitions and actions.
6. Execute application-specific work through client callbacks.

### Interrupt Service Routine Considerations

**Do not execute the state machine directly from an interrupt service routine (ISR).**

A state-machine step may execute multiple transitions, entry and exit actions, and client callbacks. Running these operations inside an ISR can increase interrupt latency and introduce synchronization problems or deadlocks.

Keep ISR work minimal. Queue or signal an event, then process it outside interrupt context.

## Application-Controlled Concurrency

ESCXML does not require a particular operating system, scheduler, or threading model. The application controls when and where state-machine execution occurs.

Possible environments include:

- Bare-metal microcontrollers
- Real-time operating systems (RTOS)
- Single-threaded event loops
- Multithreaded embedded applications
- Desktop simulation and testing

When multiple execution contexts interact with one state machine, the application must provide appropriate synchronization and serialize state-machine execution.

## Design Philosophy

| Principle | Description |
|---|---|
| **Standards compliance** | Implement W3C SCXML semantics as faithfully as practical. |
| **Predictable performance** | Minimize runtime computation through precomputed structures. |
| **Low memory usage** | Use fixed storage and avoid dynamic runtime allocation. |
| **Portability** | Support ANSI C and diverse embedded toolchains. |
| **Native execution** | Convert supported ECMAScript expressions into native code. |
| **Application independence** | Leave scheduling, event delivery, and concurrency to the client. |
| **Maintainability** | Treat SCXML as the source of truth and regenerate code as needed. |

## Project Goal

ESCXML aims to provide a **standards-oriented, portable, and efficient SCXML execution engine** for resource-constrained embedded processors.

By combining W3C SCXML semantics, native code generation, precomputed execution plans, and application-controlled execution, ESCXML makes complex hierarchical state-machine behavior practical on small embedded platforms.

## Tutorial
A provided simple like (hello world) state machine SCXML file and conversion and calls to initialize, start, and send events, and shutdown.
But it does not provide a thread loop on a queue for receiving events.  But that would be best design for using ESCXML.
[Tutorial](tutorial/ESCXML_C_Client_API_Guide.md)

## builds

cmake -S . -B build-vs -G "Visual Studio 18 2026"

run_executables.bat build-vs\generated

# build with history trace on
cmake -S . -B build-vs -G "Visual Studio 18 2026" -D ESCX_HISTORY_TRACE=ON

cmake -S . -B build-vs -G "Visual Studio 18 2026" -DCMAKE_TOOLCHAIN_FILE=C:/vcpkg/scripts/buildsystems/vcpkg.cmake -DESCX_BUILD_TESTS=ON

# for build that don't need generated from scxml use below
cmake -S . -B build-vs -G "Visual Studio 18 2026" -DESCX_BUILD_GENERATED=OFF


# run the converter
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend ir-json --output structural.ir.json


python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend analysis-json --output structural.analysis.json

## include host call back for testing callback functions in automated tests and as an example to use, don't use this command line for production output
 --cpp-external-host

## run the converter for c++
python converter/escxmlc.py machine.scxml --backend cpp --output generatedcpp --name machine
python converter/escxmlc.py converter/tests/fixtures/cpp_stage1_pass_fail.scxml --backend cpp -o generated_cpp --name cpp_stage1 --explicit-final pass

## run the converter for Pythonpython converter\escxmlc.py ^
  conformance\w3c\mandatory\Auto\test404.scxml --backend python --output generated --name w3c_test404_pass --explicit-final pass

## run the generate source
python generated\w3c_test404_pass\main.py
run_python_tests.bat generated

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
python converter\escxmlc.py converter\tests\fixtures\stage100_typed_comparisons.scxml --backend c --output generated --name stage100_typed_comparisons
python converter\escxmlc.py converter\tests\fixtures\stage101_tagged_values.scxml --backend c --output generated --name stage101_tagged_values
python converter\escxmlc.py converter\tests\fixtures\stage102_null_undefined_truthiness.scxml --backend c --output generated --name stage102_null_undefined_truthiness
python converter\escxmlc.py converter\tests\fixtures\stage103_strings.scxml --backend c --output generated --name stage103_strings
python converter\escxmlc.py converter\tests\fixtures\stage104_utf16.scxml --backend c --output generated --name stage104_utf16
python converter\escxmlc.py converter\tests\fixtures\stage105_string_index_length.scxml --backend c --output generated --name stage105_string_index_length
python converter\escxmlc.py converter\tests\fixtures\stage106_string_methods.scxml --backend c --output generated --name stage106_string_methods
python converter\escxmlc.py converter\tests\fixtures\stage107_string_ranges.scxml --backend c --output generated --name stage107_string_ranges
python converter\escxmlc.py converter\tests\fixtures\stage108_string_search.scxml --backend c --output generated --name stage108_string_search
python converter\escxmlc.py converter\tests\fixtures\stage109_replace.scxml --backend c --output generated --name stage109_replace



