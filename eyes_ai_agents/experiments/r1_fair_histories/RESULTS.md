# Fair restart and compiled boundary search

The N1221 search left 13 cases with 103 possible first
histories. This experiment reconstructs those lists from the
complete and capped receipts. Each history gets a separate
budget and advances independently through six boundaries,
eight boundaries, and full panels. Proven exclusions reduce
those lists. Capped and unrun histories carry forward.

The Python pass decided 64 of 103 histories, all incompatible
at a tested depth. It settled one entire case. The 18-second
native pass decided 28 of the remaining 39 histories, again
all incompatible at a tested depth. After these two passes
seven of the original 13 cases were excluded and only 11
histories remained. A longer native run resolved six more
histories and excluded both `(+2,+2)` framings. The cumulative
grid now has 28 excluded cases and four unresolved. No
target history produced a full-panel witness.

The five unresolved histories all reached the ten-million
node limit at depth eight. Every remaining rule rotates
by two slots in opposite directions on even and odd word
lengths. The table uses header-inclusive raw coordinates.

| Reset | Even and odd steps | Remaining first separator positions |
| --- | --- | --- |
| Raw 0 | `(-2,+2)` | Raw 1 in all panels |
| Raw 0 | `(+2,-2)` | Raw 3 in E1/W1/E2, raw 4 in the six others |
| Raw 1 | `(-2,+2)` | Raw 1 in all panels |
| Raw 1 | `(+2,-2)` | Raw 1 in all panels, or raw 2 in all panels |

The port preserves the Python branch order and feasibility
checks. For the two full-size controls, four target prefix
fits, and four target negative controls, it matched the
status and node counts exactly. Both full-size controls
returned their generating separator schedules. The audit
independently replays the returned candidate schedules and
checks target exclusions directly against the Python engine
for one resolved history in each framing.

This scope keeps the four consecutive separator aliases,
the listed parity-dependent short rotations, a common arbitrary
starting deck, and the N1221 necessary physical slot phase
test. Exact ordinary homophone grouping remains relaxed.
The two reset framings use the full nine panels, with raw 1
excluding the first cell of each panel as specified. Saved
indices are zero-based relative to the reset. Add that reset
offset for zero-based, header-inclusive raw coordinates.
The full 1,036-cell corpus was already exposed. The results
do not depend on a proposed language or plaintext alignment.

Run from the repository root in this order.

```text
uv run --no-project --with numba==0.68.1 python -B experiments/r1_fair_histories/resume.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_fair_histories/native.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_fair_histories/long_native.py
uv run --no-project python -B experiments/r1_fair_histories/audit_fair.py
```

The native driver builds with GNU C++ and OpenMP in the
existing `eyes-kissat-proof-n859:latest` Docker image. The
search uses no external data or solver. Prior results,
serialized inputs, corpus and source hashes, budgets, and
statuses are recorded in the JSON receipts.
