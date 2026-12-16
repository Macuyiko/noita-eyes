# N180: SAT-witness capability for header-rank phases

Frozen before native structural/source searches. Model remains N179:
p=q(c)-q(h)-t mod83, shared bijection q,q0=0, shared support<=37 including0,
first symbol h is state and body t=fullpos-1. No language/crib assumed.
Copy N179 encoding BYTE-identically; independent equivalence/schema audit
already exists, but N179 native/runtime failure is not rewritten as a pass.

New backend: python-sat1.9.dev17 Minisat22 plain solve(), no proof logging,
default phases/order. Preliminary ONE tiny root-unit SAT tool smoke exited0,
unlike some G3 proof/limited paths. This is not enough to validate the backend:
run all96 reused tiny structural cases and764 counter assignments plus native
hard-PHP parent termination/reap BEFORE any source fit. Reuse these as regression
fixtures, not fresh independent decision calibration. Native UNSAT remains
UNSAT_UNVERIFIED, NEVER a target exclusion, since no proof is supplied here.

Use stable N179 local venv with exact same package binary, no code/seed tuning
after source evaluation. One solve per job,90sec parent deadline from logged
SOLVE_ENTER (includes bootstrap overhead),105sec safety from spawn, polling .05s.
Kill and reap; record returncode/times/stdout/stderr and artifact status.
Nonzero/missing outputs/deadline UNKNOWN. No forced-success exit, callbacks,
limited-call API, environment variable or dependency change during fits.

Fresh source decision checks: seeds180001/180002, K26/37; sample q then subtract
q0; C inverse; uniform K-subset S; uniform header each panel; body codes iid
uniform S. Encode with circular rank p+q(h)+t; no coverage/no-double/heading
conditioning. Global relabelings180101/180102; transported q reanchors q0 while
S is unchanged. Source keys/hash/body codes supplied only to preparer/evaluator,
NOT workers. Workers read job prefix plus fixed code only. Both views freeze
before evaluation; require valid SAT PREFIXwitness for allfour. No exact-source-
key recovery requirement or meaningful text calibration. First pair fail stops
second pair/actual; second failure stops actual. Suffix membership diagnostics
only after freezing, never gate-tuned or refitted.

If allfour pass: actual, one common global renaming180501, N174 matched joint0/1
without replacement. Matched preserve headers/raw full/body split counts/N15
literal contexts/equality/history; not inferred q/S counts. Global is invariance,
not independent statistical negative. Same90sec/one-call budget to each. At most
8jobs/720requested seconds. No completion-speed or2-control pvalue inference.
Return witness compatibility only; failed suffix is a failed frozen key, not
an exclusion. No actual translation/LM/crib fit in this experiment.

Sole data/corpus.json full1036 SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Fit full[1:floor(2*n/3))679, original348suffix unused by solver; no boundary
reset. Body b=fullpos-1; otherwise zero-based/header-inclusive/half-open.
All actual values and prior source truths already exposed; fresh seeds are
domain separation, not a claim of human blindness or untouched target data.

Falsifier for capability: any planted-source job cannot return a verified valid
prefix witness under budget; then actual jobs UNRUN. False UNSAT on known
feasible input is an implementation failure. Falsifier for an interesting target
key: prefix-only witness fails full-support suffix replay or matched controls
show comparable fitting; neither establishes general impossibility.

Independent checker: copy only N179 independent schema/counter/circular helper
source, no producer/native imports. Rebuild exact CNF/hash, source RNG/key/gauges,
every SAT literal and q/S/circular replay, frozen suffix membership, parent
status/budgets/reap, gate/UNRUN list and3damaged artifacts. UNKNOWN stats unavailable
remain unavailable. No native UNSAT certificate/exclusion. Ledger afterward;
baseline verify before claim. No network/source/game/foreign cipher code/contact.
