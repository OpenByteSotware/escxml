# Stage 149: mandatory W3C assertion 422, invoke startup ordering

This stage adds a generated ANSI C regression covering the SCXML requirement that invokes start only after the initial macrostep reaches a stable configuration. The adapted parent raises an internal `ready` event during entry to an invoking state. The event updates `order` before the immediately-completing child can deliver `done.invoke.worker`. Only `order === 2` reaches top-level `pass`; any premature completion reaches `fail`. The generated standalone harness is compiled with `gcc -std=c90` and executed with `--explicit-final pass`.

The stage builds on the supplied Stage 148 baseline. No runtime or converter production code changes were necessary for this case. Assertion 422 remains `MAPPED` in the W3C manifest because this is an adapted regression, **not** the byte-exact official W3C test. Assertion 423 remains separately covered by the Stage 148 adapted test. Neither result establishes complete W3C conformance.

Run focused tests from the project root:

```
python3 -m unittest discover -s converter/tests -p 'test_stage149*.py' -v
python3 -m unittest discover -s converter/tests -p 'test_stage148*.py' -v
```

Next priorities: official fixture verification for 422/423, then unmapped or `MAPPED` mandatory error-handling and datamodel assertions, with separate verdict evidence.
