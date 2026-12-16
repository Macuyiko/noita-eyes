# The blank-translation exclusion survives any single mistaken input equality

N842 strengthens the scope of the existing N632/N717 conditional obstruction.
**Dropping any one of the96 direct equal-input assertions does not repair it.**
Every one of576 single-omission cases has an independently certified residue
capacity contradiction. Thus any regular84-position-group blank-translation
model with a common initial board needs **at least two** of those assertions
to be false. This is a lower bound, not a claim that two errors suffice.

The84-cell circle idea considered here is exactly covered by N632; it was not
rerun as a new cipher fit. This experiment analyzes robustness of the same
equations, not an independent ciphertext signal or a new actual key.

## Same model and hypotheses

83 distinct tiles plus blank, positions forming a group of order84. Each input
uses one fixed translation, emits the encountered tile and swaps it with blank.
Common arbitrary initial layout/reset; no input-alphabet cap. After projection
to C2 or C3, initial token coordinates must occupy each residue exactly42 or28
times. Blank coordinate0 is an origin gauge and is never a removable assertion.

The three trimmed repeated-input-word hypotheses are raw:

- E2[40:71)=E2[75:106):31 direct assertions.
- E4[58:90)=E5[59:91):32 direct assertions.
- E4[69:102)=W4[72:105):33 direct assertions.

These are plaintext hypotheses, not ciphertext facts. No entry equality,
extra overlapping E4/E5 word, stutter, Caboose or language assumption is added.
The first0/1/2 raw cells treated as external are separate common-reset frames.
The full1036-cell corpus is loaded; no additional crop or panel join is used.

As in N632, ciphertext determines symbolic initial-token edges for the blank.
Two presumed equal inputs on edges a->b and c->d give the homogeneous projected
equation q_b-q_a-q_d+q_c=0. A group quotient is balanced over all84 initial
tokens. False projected equations imply false input equalities; true projected
equations do not establish input equality or a physical cipher key.

## Exact one-omission result

For each framing and each prime, rebuild the baseline plus all96 matrices with
one direct equality removed. The anchor is retained. All582 matrices exactly
match the original N632 formulation before omission; baseline arrays are
compared with the hash-pinned original artifact.

| External first cells | Largest forced class after any one omission | C2 capacity | C3 capacity |
|---|---|---:|---:|
|0|64..65 for both fields|42|28|
|1|65..66 for both fields|42|28|
|2|65..66 for both fields|42|28|

Equal coordinate signatures in the homogeneous nullspace mean the corresponding
tokens have the same residue in every solution. Each listed class exceeds its
available capacity, so none can be a balanced coordinate layout. No SAT/CP
solver, timeout, optimization or assignment search is used. The preregistered
nullspace-enumeration fallback was never needed and is not credited as tested.

Every group of order84 has a quotient C2 or C3, as proved in N632: its normal
Sylow7 subgroup leaves a group of order12, which has one of those quotients.
Since neither projection can satisfy all but one direct assertion, **no regular
84-group translation model can do so**, regardless of which quotient exists.
The binary result also transfers to N717's broader model whenever its balanced
fixed input-colour-increment premise holds.

This does not identify which plaintext assertion is false, or establish that
the cipher is a blank-translation model. Rejecting an entire repeated-passage
interpretation drops31..33 assertions and is a different relaxation; this study
does not test that. A model may also be wrong for reasons unrelated to those
word hypotheses. No confidence ranking of individual isomorphs follows.

## Certificate and physical controls

The native RREF implementation supplies each basis row together with its exact
linear combination of the original equations. The independent auditor:

- reconstructs token transport through literal board swaps;
- checks the old N632 matrices and all raw/payload coordinate conversions;
- verifies42321 basis-row combinations across582 target and6 control cases;
- confirms every omitted equation has coefficient0 in its case's certificates;
- verifies canonical RREF and that all retained original rows lie in its span;
- independently reduces coordinate unit vectors and rebuilds every forced class.

Therefore these are checked algebraic contradictions, not unverified native
rank/status claims. Sparse input equations and full combination coefficients
are retained in cases.json.gz; input/output/code hashes are in result/audit JSON.

Three fresh physical C84 controls, one per framing, use37 inverse-free offsets
and the same true input-word structure. Their arbitrary initial layouts give
balanced generating coordinates satisfying every equation for both primes.
They have no adjacent repeated ciphertext. Independent inverse-position replay
checks all3081 source moves and input equalities; their exact true coordinate
vectors pass every native/certificate check without a false contradiction.
These are equation/codec controls, not unknown-key recovery or statistical nulls.

Audit PASS. All582 target cases complete; no enumeration caps, retries or
post-evaluation changes of model/equality policy occur. The six overlapping
framing/field settings are not independent statistical replications. No
plaintext/language/key recovery, historical mechanism identification, global
GAK/XGAK exclusion or solved-puzzle claim is made.

Sole actual data/corpus.json SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates zero-based/header-inclusive/half-open; payload index=raw-offset.
The original N632 result remains unchanged, SHA256:
8822fe0f99b7f6c7782f9bef40b9bc19b648a207c9f84c6968969c56275fe8fa.
All target structure was exposed; no held-out prediction or p-value is claimed.
Native RREF compiled with Zig0.16.0:

```text
zig cc -O3 -shared -o experiments/blank_policy_one_error/rref.dll experiments/blank_policy_one_error/rref.c
uv.exe run --no-project python -B experiments/blank_policy_one_error/run.py
uv.exe run --no-project python -B experiments/blank_policy_one_error/check.py
```
