# Stage 1 numeric update: Math.sign and Math.cbrt

This complete source archive is based on the latest supplied ESCXML.c baseline.

Changes:
- Converter lowers Math.sign(x) to a generated C90 helper, preserving zero and NaN inputs.
- Converter lowers Math.cbrt(x) to a C90 helper using pow(), including negative arguments.
- Adds argument validation regression tests.
- Adds explicit pass/fail SCXML fixtures in converter/tests/fixtures/stage_numeric_sign_pass_fail.scxml and stage_numeric_cbrt_pass_fail.scxml.

Validation: focused Python tests passed; both SCXML fixtures converted, generated C compiled with gcc -std=c90, and executables exited successfully with --explicit-final pass. MSVC and full suite not rerun here.

Limitations: pow-based cube root may differ in precision from ECMAScript Math.cbrt and extreme values need further testing. Full ECMAScript numeric conformance is not claimed.
