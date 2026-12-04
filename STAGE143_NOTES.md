# Stage 143: invoke lifecycle ordering regression

Baseline: user-uploaded `ESCXML.c` (Stage 142).

Added a focused native C90 callback regression for W3C 422/423 ordering:
- At invoke startup, the owner state must already be active.
- The internal queue must be empty at the invoke startup boundary.
- An external event sent synchronously by the invoke-start callback must be queued, not dispatched reentrantly.
- The state remains active until the next external macrostep, which consumes the queued event and reaches `pass`.

This extends the existing Stage 127 native generator/runtime test. Assertions 422/423 remain **MAPPED**, not PASS-ADAPTED, because the original W3C fixture was not included in the supplied baseline. No runtime or converter production code changed.

Run: `python3 -m unittest discover -s converter/tests -p test_stage143.py -v`
