# Stage 80 W3C conformance harness

The harness runs **generated native adapters**, not SCXML directly. The future SCXML-to-C generator imports each official W3C SCXML machine, emits one executable, and registers it in `W3C_TEST_REGISTRY.csv`. Exit status `0` is the success verdict by default.

```sh
python3 conformance/harness/run_w3c.py --registry conformance/W3C_TEST_REGISTRY.csv --root . --dry-run --json conformance/results/w3c.json --junit conformance/results/w3c.xml
```

Useful filters:

```sh
python3 conformance/harness/run_w3c.py --registry registry.csv --root build --test 504
python3 conformance/harness/run_w3c.py --registry registry.csv --root build --profile core
```

The JSON report is the machine-readable source of truth. JUnit XML is emitted for CTest, Visual Studio, and CI integration. Missing generated executables are `SKIP`; wrong verdicts are `FAIL`; launch failures and timeouts are `ERROR`. The runner never changes runtime semantics and uses only the Python standard library.
