# N190: preserved pre-cipher logging failure

Runtime admission failed before any native cipher solve. `event(name,**kw)`
was called with a metadata field also named `name`, raising TypeError before
the PHP solve and the first tiny cipher solve. This is a Python logging bug,
not evidence of a native solver defect or cryptanalytic result.

Zero deadline correctly launches no process. Spin1s is killed/reaped after
1.02355s. PHP exits1 after.21240s; batch exits1 after.22239s. The batch reaches
64 Boolean solver calls and a BOOLEAN_BATCH_DONE marker, but emits no result
and exits1; no Boolean outcome is admitted as a passed native check. First
tiny CNF is loaded but CNF_DONE/SOLVE_ENTER logging fails before its solve.
Parent run exits0 while recording the failed runtime gate, not a successful
solver admission. All four full sources and all four actual/control workers
are UNRUN. Source gate false; no key, feasibility/exclusion or plaintext.

All original code, frozen protocol, inputs, full-key jobs, logs, process receipts
and results remain unchanged. Independent failure checker reconstructs2054
physical source body cells/RNG, exact prefix-only worker payloads, hashes and
deadline/kill/reap state, and rejects2 damaged process receipts. It imports
no worker/encoder/producer and executes no native code. Checker exits0.
It does not pretend to verify the unavailable Boolean results or a full
source CNF/native recovery. Statistics from unfinished/failed workers are
unavailable, not zero. Stable runtime file hashes and persistent paths retained.

Full1036 cells from sole data/corpus.json retained. Planned worker prefix679
body cells plus9 IVs, full[0:floor(2*n/3)), t=fullpos-1;348 suffix excluded
from worker payloads; zero-based/header-inclusive/half-open, target exposed.
No actual target CNF or fit. N189/N50 outcomes unchanged. Puzzle UNSOLVED.

A separate corrected invocation may rename only the logging formal parameter,
with byte comparison for the rest of the worker, unchanged encoder/process/
budgets, fresh sources and separately recorded admission. This failed run must
not be overwritten or relabelled as a pass.
