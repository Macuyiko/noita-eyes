# H5 adds a real joint constraint; four triple cases remain unresolved

**Five exact branch exclusions, four UNKNOWN; no full-family exclusion or key.**
Adding H5 to the surviving H1/H3/stutter hypothesis set gives five independently
proof-checked impossible nine-card triple-geometry cases. Four canonical cases
remain UNKNOWN after substantial native search. The construction remains open.

## What is new

N730 supplied a necessary-geometry chart for H1/H3/stutter after dropping H2.
The new hypothesis is H5, W1[29:57)~E2[34:62). No E4/E5 equality is imposed.
The four equal-input-word hypotheses in this test are:

| Name | First passage | Second passage | Transported map domain |
|---|---|---|---:|
| H1 | E2[40:71) | E2[75:106) | 27 |
| H3 | E4[69:102) | W4[72:105) | 28 |
| H5 | W1[29:57) | E2[34:62) | 22 |
| Stutter | E1[34:50) | W1[34:50) | 14 |

These are plaintext/input hypotheses, not consequences of ciphertext isomorphs.
All 1036 corpus cells determine initial-slot transport. Initial blank token is
0 and tile c starts at token c+1. Each token is assigned a distinct unordered
triple of nine card identities; blank triple is fixed to 012 by card gauge.
Each passage must act by one card permutation under this common chart.
No input alphabet cap, stable-extraction recipe, or complete physical head
histories are encoded. SAT would only establish necessary compatibility.

The stutter's ten fixed tokens and paths with 3/2/2 vertices restrict its card
action to one 3-cycle or one 4-cycle (N723). Root-preserving card renaming reduces
these 924 actions to nine exhaustive cases. The independent audit explicitly
conjugates each representative under all S3 x S6 root-preserving renamings and
checks disjoint coverage of all 924 actions.

## Calibration and search

Two fresh geometric fixtures 796000/1 have arbitrary hidden charts, other
hidden card actions, the same four map-domain sizes, and the actual stutter's
ten fixed tokens and 3/2/2 path shape. They use a fixed four-card stutter cycle.
Both supplied keys satisfy every clause; unknown-chart calls recover valid
geometry in 0.525 and 0.358 seconds. They are geometric fixtures, not full
physical-cipher sources or hardness-matched controls. No null/p-value is claimed.

All nine actual cases then receive one 40-second Glucose4 call, with up to16
parallel workers, no hints or retries. Five calls finish in 1.44..1.87 seconds.
Four timeout in 40.06..43.38 seconds; the largest soft-limit overrun is retained.

| Case | Result | Conflicts | Native solve seconds |
|---|---|---:|---:|
| 0 | UNKNOWN | 392522 | 43.384 |
| 1 | CHECKED UNSAT | 33416 | 1.439 |
| 2 | UNKNOWN | 376036 | 40.130 |
| 3 | CHECKED UNSAT | 39753 | 1.868 |
| 4 | UNKNOWN | 379701 | 40.056 |
| 5 | CHECKED UNSAT | 40688 | 1.779 |
| 6 | CHECKED UNSAT | 36861 | 1.628 |
| 7 | UNKNOWN | 365770 | 40.231 |
| 8 | CHECKED UNSAT | 39750 | 1.716 |

Positive conflicts/decisions/propagations establish actual search, not presolve
stalls. Pure presolve time is not separately measured. This is SAT, not CP-SAT.
The producer wrote every per-case record and the final UNRESOLVED receipt,
then the execution tool reported exit code1 without a traceback. Cause is
unestablished; do not describe the producer as a clean exit. It was not rerun.
The independent auditor exits0 and validates all retained receipts/artifacts.

## Independent validation

The auditor rebuilds transport by physical board swaps; reconstructs every CNF
with N727's separately implemented regenerator; checks source SAT assignments
and direct triple/card images; and verifies all five native proofs with the
external drat-trim checker. Every proof returns `s VERIFIED`, in about1.5..1.8
seconds. False-empty-proof rejection and true-unit-contradiction acceptance
controls pass. All3456 n4 chart/action assignments agree with direct semantics.
Exact executable, code, corpus, source-key and result hashes are recorded.

The first audit invocation compared numerically sorted masks with lexicographic
triple order and failed before proof checking. Only that auditor comparison was
corrected. Search formulas, cases, models and native results were unchanged.

## Is H5 actually additional information?

A post-search deterministic check uses the exact frozen N730 case7 chart,
without fitting or selecting another chart. For each passage, each card has a
binary membership profile across the source triples. A card permutation exists
exactly when the multiset of these profiles matches the corresponding target
profiles. H1, H3 and stutter match; H5 does not. The mismatch certificate and
old-model hash are retained in audit.json.

Thus H5 is not implied by the other three necessary map constraints. This does
not establish that H5 caused each of the five UNSAT branches: counterfactual
branch results without H5 were not established. The old chart had already
failed physical replay (N733/N765), so it was not a viable key newly eliminated.

## Limits and next criterion

No new actual chart, input text, key, letter mapping or language was recovered.
Cases0/2/4/7 remain undecided; UNKNOWN is not an exclusion. This frozen run does
not justify an unchanged longer campaign. The usable result is a proof-backed
restriction on future geometry inference, and a demonstrated non-redundant H5
constraint. Future recovery must include it and ultimately validate physical
histories; arbitrary geometric witnesses are insufficient.

All target data were already exposed. No held-out prediction or blind discovery.
Coordinates are zero-based, header-inclusive, half-open. Sole corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

Reproduce the frozen search only intentionally (it overwrites experiment files):
`uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/triple_h5_joint/run.py`.
Audit retained results with `uv.exe run --no-project python -B experiments/triple_h5_joint/check.py`.
