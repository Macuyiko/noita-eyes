# N192: native-cardinality runtime passes; full source gate fails

ALL FOUR fresh joint unknown-key sources time out at the frozen120s parent
deadline. No full key is returned. ALL actual/control workers remain UNRUN.
This does not exclude the arbitrary-reserve IV model, identify a language,
recover plaintext or solve the puzzle. N191's failed gate is unchanged.

## Equivalent primary representation

Same N188/N189 model: common83-card reset, first raw IV swap without reserve
update, non-top body emit/swap followed by an arbitrary82-reserve permutation,
shared support<=30, all cycle partitions. Joint unknown u/G/A uses an inactive
fixed dummy at u. No crib, language or supplied-key phase hint.

P row/column and Z exactly-one constraints are positive clauses plus native
AtMost1. Each M[t] has native AtMost30. P permutation and recurrence imply
constant membership cardinality, so projected P/M/Z models are exactly those
of N189: every native model has the uniquely determined threshold extension,
and every N189 model projects to these native constraints. This is a different
representation/backend, not a stronger model or new ciphertext observation.

The full formula has14442 externally named primary variables,1282932 ordinary
clauses and257 native at-most constraints. N189 had204162 named variables and
2605283 clauses. Threshold auxiliaries/explicit final-threshold links are
removed. No claim about native internal memory, causal speed improvement or
recovery capability follows from these size counts.

All12288 degree2/T2/cap0..2 primary assignments agree with N189's deterministic
threshold extension and independent semantics. The checker repeats that
projection without importing the encoder. A separate POSTFIT empty-support/
no-observation edge witness is checked and labelled as such; it was not an
extra prefrozen native admission case or a source-gate repair.

## Runtime and full source results

Persistent pinned Python3.11.14/python-sat1.9.dev17/MiniCard plain solve,
native unweighted at-most API. Process module BYTEsame N191. Zero launches
no child; spin1s and native PHP30into29 with native hole bounds at1s are
killed/reaped. The30s native batch exits0 in.29258s:64 Boolean oracles,
128 fixed signed-cardinality cases including bounds0/n,32 degree4 IV cases
(19SAT/13exhaustive-oracle UNSAT) all pass. Tiny keys replay every body cell
and every tagged ordinary/native constraint. These are not full-size native
UNSAT proofs.

Fresh192001/192002 sources use random83-card decks/arbitrary82-reserve
permutations/30 selectors/random IVs/iid choices at original lengths. Related
global views192101/192102 are not independent replications. No seed rejection
or coverage conditioning. Worker payloads contain only prefix raw rows and
generic dimensions/name/mode; true u/G/A and suffix stay outside the fitter.

| View | Result | Parent elapsed seconds | Child exit / reaped |
|---|---|---:|---|
| source0 | UNKNOWN_TIMEOUT | 120.015737 | 1 / yes |
| source0_global | UNKNOWN_TIMEOUT | 120.008846 | 1 / yes |
| source1 | UNKNOWN_TIMEOUT | 120.010798 | 1 / yes |
| source1_global | UNKNOWN_TIMEOUT | 120.011072 | 1 / yes |

Each gets the SAME120s parent allowance including launch/encoding/load/solve/
extraction/serialization, measured from beforePopen. All reach FORMULA_DONE
and SOLVE_ENTER; total480requested/480.04645actual seconds. No retry, longer
deadline, phase repair or replacement. Child exit1 is intentional timeout
termination and reap, not a hidden accepted result. Models/statistics after
kill are UNAVAILABLE, not zero. Parent run terminal exit0 records failed gate.
Fresh sources and changed backend mean no paired causal comparison to N191.

## Independent audit

Final checker imports neither worker, encoder, producer nor native solver.
It reconstructs all sources/keys/RNG and2054 physical source body cells,
the new native constraint schema, process budget/stages and all payload/code/
native-file hashes. ALL5131728 ordinary clauses and1028 native constraints
for four supplied source keys pass and match loaded formula/observation hashes.
Known positive witnesses validate the questions, not recovered unknown keys.
Tagged frames and constraint kinds are hashed, rather than calling the native
constraints ordinary CNF clauses. Legacy helper names do not change that scope.

Eight damaged status/reap/input/stage/key/truth-leak/native-bound artifacts are
rejected. Final checker terminal exit0. No live workers remain. Per-key physical
C/R/S hashes, formula receipts and independent audit bindings are retained in
inputs, logs and report/audit. No native unproved UNSAT or timeout is used as
a cipher exclusion.

Sole corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 cells retained. Jobs contain679 bodyprefix+9IV, raw
full[0:floor(2*n/3)); t=fullpos-1, zero-based/header-inclusive/half-open.
348 suffix outside jobs; actual data previously exposed. Actual, TWO N182
joint controls and N183 global-relabel workers/formulas are ALL UNRUN. No
target/control score, p-value, historical key or plaintext result.

Commands:

```
uv run --no-project python -X utf8 -B experiments/iv_native_cardinality/projection.py
uv run --no-project python -X utf8 -B experiments/iv_native_cardinality/prepare.py
uv run --no-project python -X utf8 -B experiments/iv_native_cardinality/run.py
uv run --no-project python -X utf8 -B experiments/iv_native_cardinality/check.py
```

All exit0; this is runtime/projection validation plus a FAILED source decision
gate. Correct execution and smaller formulas do not make the cipher solved.
