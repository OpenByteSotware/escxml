Stage 6: inverse hyperbolic ECMAScript Math.asinh/acosh/atanh

- Converter expression whitelist and C backend now recognize the three single-argument methods.
- C90 static helpers are emitted only when referenced. No dynamic allocation.
- Focused lowering and arity regression tests: converter/tests/test_stage6_inverse_hyperbolic.py.
- Numeric edge behavior is approximate; domain and infinity handling depends on target floating-point library. Not a claim of complete ECMAScript Number parity.
