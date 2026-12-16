# Exact binary positions cut CNF size about fourfold; recovery remains unresolved

N826 replaces the N673/N825 one-hot position encoding with bit circuits for the
same physical Naugam model. **UNKNOWN**, no Boolean model/key/forecast/actual fit.
This is an implemented and checked representation change, not a new mechanism
or a cipher exclusion. Smaller input size does not establish faster recovery.

| Fixed exposed source673000 training instance | One-hot N825 | Binary N826 |
|---|---:|---:|
| Physical position variables | 19028 | 19028 |
| CNF Booleans | 3124773 | 780599 |
| Clauses | 12408575 | 3116017 |
| Input bytes | about285.4million | 71824410 |
| All16workers launched | 55.61s | 13.62s |
| Unknown-key result | UNKNOWN | UNKNOWN |

The binary model has133196 primary position bits and647402 auxiliary gates,
plus one fixed true literal. The saved CNF SHA256 is
0a8935e978c62f1927fe0511f9b4f5e70d4a643f6d38984ff06ea99959550c7b.

## Exact model and changed encoding

Same p83/D33/S8/K41/common arbitrary reset, emit-before-swap/right-rotation,
original three trimmed word hypotheses/untied entries. Seven little-endian bits
per position, exact0..82/selected0..40 bounds, constant ripple additions, modular
wrap comparisons, bit equality tests and conditional swap/rotate updates.
Identical gate/modular expressions are shared; tautological clauses and constant
gates simplify. No one-hot position selectors/sequential AMO are used.

The N669 prefix/word-position quotient is reused, with every selected and
nonselected physical transition encoded. Generic necessary binary tables,
AC/Hall prefilter and lazy refinement are omitted. Root pairwise bit inequalities
give a permutation. Given that root deck, induction over each ciphertext edge
forces each retained card's position to follow the exact selected swap and
rotation. Dead cards after their final output need no stored worldline: their
implicit physical positions evolve in the same complete deck, and they are not
selected again. Thus per-state occupancy constraints are redundant, not relaxed.
Word transports are still plaintext-equality hypotheses, not observations.

The source, split and evaluation gate are unchanged: exposed source673000,
667 training cells from panels0,1,2,6,7,8;360 reserve cells from3,4,5. No source
key pins/hints or supplied inputs enter the unknown solver. A first model would
require full clause validation, literal physical replay and a training-only
bijective input-name alignment frozen before360 physical forecasts. No model
exists, so no alignment/prediction is made. Actual Eyes fitting remains UNRUN.
This is not a blind benchmark; the source key/data were previously exposed.

## Validation and native result

Before unknown fitting:

- Gate truth checks and6963 legal modular-add assignments cover all x,c at
  p5,7,83, with out-of-range domains also rejected.
- All30960 physical keys for12 tiny problems agree with CNF root-assumption
  queries, preserving exactly15 valid keys. Four fully encoded negative cases
  are UNSAT; these are not N673's partial placeholder CNFs.
- The complete supplied source key extends to every Boolean and satisfies all
  3116017 clauses. Construction plus that full check takes12.308s. A supplied
  key is not unknown recovery.
- Same16worker Painless configuration passes all12 new tiny native fixtures;
  returned SAT models are checked against their clauses.

One unknown call, unchanged immutable Painless image from N825, Kissat4.0.2,
16 workers/local HordeSatsharing1/default diversification/no distributed MPI,
native600s/external660s16CPU64GiB cap. Workers launch13.62s, sharing13.63s.
The native timeout is soft: resolution ends627.406623s, measured628.252s including
teardown, exit0. The external guard is unused and no OOM occurs. The overrun is
not relabelled as a hard600-second run or assumed to be idle cleanup.

All16workers actually search. Aggregate counters:

- 43933146 conflicts,303982295 decisions,11265307106 propagations,807852 restarts.
- Sharer receives34832566clauses, makes5694398broadcast selections and filters
  7899650at import. These are events, not independent discoveries/native imports.
- User/system CPU9782.275480/61.568262seconds; peak RSS13699484KiB.

Counters are raw totals, verified against N825's pinned Kissat C adapter, despite
its misleading *PerSec/*PerConf field names. More decisions/conflicts do not
measure closeness to the hidden key. Runtime boundaries differ from the one-hot
run, and this single exposed instance does not support a general speedup claim.

Independent audit PASS,3.087s: a separate prefix/suffix-live/union reconstruction
matches every position group/domain/transition, independent inverse-position
physics reproduces all tiny key sets, root-pinned SAT checks agree on all30960
keys, and24338tiny known-key clauses plus all3116017full clauses pass independent
evaluation. It checks528primitive gate truth assignments (AND arities2..7,
XOR and MUX), all native tiny SAT literals/UNSAT statuses, model/input/code hashes,
fixed worker/image/limits, native clause count, terminal/non-OOM state, actual
parallel CPU samples and sharing/worker statistics. A separate in-run independent
full known-key reconstruction also passes in4.545s. These are overlapping checks,
not independent dataset replications.

## Scope and provenance

The original one-hot artifacts remain immutable. The binary runner reuses
N825's lightweight process/resource runner, including its legacy container-name
prefix; the new mount points, model hash and new receipt identify this run.
No source/header/parameter changes, native retry, seed sweep or post-evaluation
encoding change. This closes this frozen binary-circuit recovery attempt only.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
This experiment reuses the frozen source rather than replacing the actual
analysis corpus with a fixture. Raw zero-based/header-inclusive/half-open,
source payload raw-1. No language, p-value, blind historical forecast or family
exclusion. Exact source/key/input/model/image/code/log hashes in known.json,
result.json and audit.json. Commands:

```text
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/naugam_binary_cnf/preflight.py
uv.exe run --no-project python -B experiments/naugam_binary_cnf/run.py
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/naugam_binary_cnf/check.py
```

The smaller exact representation is available for a justified future method,
but this outcome does not justify an unchanged longer default retry. Recovery
still needs a demonstrated algorithmic or identifying improvement.
