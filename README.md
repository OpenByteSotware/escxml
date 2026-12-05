# ESCXML
Embedded SCXML engine
This project provides the converter from SCXML files to ANSI C generated code.  Coming soon other languages

This engine maintains O(1) processing no matter how big the state machine.  By using state tables, event tables, and plans this is achieved.
The startup is O(n) for number of states to generate plan, but startup is still fast.  

ECMA script is convertered to C lang so no interpretation takes place.  This speeds up processing also.  Other Converters (QT etc) use a javascript engine.
This leads to slow processing.  

## Platform support

Normal ARM, x86, Windows, Linux and Green Hills builds use ordinary const reads. Define `ESCX_PLATFORM_AVR=1` for classic AVR targets to enable `PROGMEM` and typed `memcpy_P` reads for function pointers.

## Strict validation

    gcc -std=c89 -pedantic-errors -Wall -Wextra -Werror \
      -Iinclude -Iexample src/*.c example/SimpleMachine.c \
      tests/test_state_machine.c -o escxml_test

The package tests switch-selected transitions, an unconditional selector, and the no-match path.

## Tutorial
[Tutorial](tutorial/ESCXML_C_Client_API_Guide.md)

## builds
cmake -S . -B build-vs -G "Visual Studio 18 2026"
run_executables.bat build-vs\generated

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



