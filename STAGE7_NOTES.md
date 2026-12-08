Stage 7: ECMAScript Math.expm1 and Math.log1p

- Added bounded C90 helper generation for both functions, emitted only when referenced.
- Small arguments use short Taylor series to avoid cancellation; other arguments use C90 exp/log.
- Supports existing single-argument arity diagnostics and expression validation.
- Test fixture: stage7_expm1_log1p_pass_fail.scxml. Generate with --explicit-final pass.
- Validation: focused Python tests pass; generated fixture compiled using gcc -std=c90 and returned 0.
- This is not complete ECMAScript Number edge-case conformance, nor Windows/MSVC validation.
