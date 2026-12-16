# Execution record

Initial preparation stopped before any optimizer/recovery fit because Numba0.68.1
rejects float(bool) in the trace-serialization line. Session74091 was polled
terminal exit1. Existing generated NPZ files are pre-fit preparation only; no
source/passage/key/carrier retry or selection occurred. The only compiler fix
replaces float(take) with (1.0 if take else 0.0). Model, proposals, parameters,
score, source generation and acceptance decision are unchanged. Initial error:
'TypingError: No implementation of function float found for signature float(bool)'.

Pre-fix engineSHA256ea437036cadec44630bd429350387cc5f086dc44bc31a71f00c120c099799215.
Corrected preparation session26630 completed, explicitly polled terminal exit0.
Independent audit reconstructs that pre-fix hash by reversing the single trace
serialization substitution. No recovery fit preceded the correction.

Original worker10776 and conjugate57872 completed all16restarts, explicitly
polled terminal exit0/reaped. Fit times21.0126274/21.4161501seconds include native
compilation and snapshot checks; no safety interruption or restart. Both used
the same budgets/fit seed, distinct transported raw data and independent process.

Independent auditor73461 completed and was explicitly polled terminal exit0,
including512trial/current trace steps, all32saved keys and frozen suffix scores.
First pair fails; remaining14fit files absent. Post-freeze true-key score
comparison is diagnostic only and changes no fit or selection. No live jobs.
