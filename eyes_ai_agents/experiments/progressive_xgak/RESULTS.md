# N2310–N2314 — Single-rotor progressive XGAK

**Status: the single-rotor cyclic progressive XGAK is excluded on this corpus
for every natural plaintext alphabet of at most 37 symbols under a common
phase. No plaintext, key, language, or full solution is claimed. The broader
one-fixed-permutation model with a non-cyclic permutation and the general
GAK/XGAK family remain open.**

## Model tested

The classical progressive cipher, viewed as the one-class XGAK limit. A single
fixed 83-cycle `V` is applied to the 83 ciphertext labels after every plaintext
symbol. Every plaintext symbol `p` has a fixed read head; at aligned time `t` it
emits `V^t(s_p)` for one fixed `K`-subset of labels. Equivalently, an arbitrary
keyed initial stack and read subset are absorbed into `V` and `S`.

The exact necessary and sufficient occurrence-time reduction is:

`(c,t)` is observed, and there is a permutation `p_c` of the 83 cycle
positions with `|{(p_c - t) mod 83 : (c,t) observed}| <= K`.

Frame A treats `raw0` as external and starts body time at raw1. Frame B includes
`raw0` and starts at raw0. Frame B adds raw0 constraints to a constant shift of
the body times; Frame A being infeasible therefore also excludes Frame B.

## Main result

- Frame A, `K = 37`: **UNSAT**.
- The one-hot SAT CNF has **636,289 clauses** and was produced from the frozen
  corpus (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`).
- A **457,030,354-byte DRAT proof** was generated and independently checked by
  `drat-trim`: **exit 0, `s VERIFIED`, 117.634 s**. The checked CNF had 38,502
  of 636,289 clauses in the core and 781,838 core lemmas.
- Since feasibility is monotone in `K`, the result excludes every
  `K <= 37`, including letters/space/digits/punctuation alphabets.
- Frame B is excluded by the time-shift argument above.
- **No language attack was run:** the structural falsifier fired before the
  plaintext/key stage. The shared opening tree is therefore not evidence for
  the progressive mechanism, and no opening phrase is established.

## Controls and calibration

| Case | Solver | K | Result | Time |
|---|---|---:|---|---:|
| tiny two-symbol-at-t0 negative | CP-SAT | 1 | INFEASIBLE | 0.003 s |
| synthetic A plant (same tree/lengths) | CP-SAT | 37 | UNKNOWN | 121.4 s |
| synthetic B plant | CP-SAT | 37 | UNKNOWN | 121.4 s |
| tiny two-symbol-at-t0 negative | Cadical195 | 1 | UNSAT | 0.0002 s |
| synthetic A plant | Cadical195 | 37 | SAT | 4.79 s |
| synthetic B plant | Cadical195 | 37 | SAT | 3.82 s |
| target Frame A | Cadical195 | 37 | UNSAT | 162.77 s |
| target Frame A proof rerun | Cadical195 | 37 | UNSAT | 170.37 s |
| panel-shift structural control 1 | Cadical195 | 37 | UNSAT | 4.89 s |
| panel-shift structural control 2 | Cadical195 | 37 | UNSAT | 7.74 s |

The SAT positive controls returned valid cycle permutations, used 37 slots,
passed independent occurrence replay, and preserved the corpus panel lengths
and nested opening tree. The structural controls preserve panel lengths,
per-panel symbol counts, and within-panel no-doubles but break the common-time
alignment; both were infeasible under the same encoding and budget.

The OR-Tools CP-SAT positive-control gate failed: its two synthetic positives
were UNKNOWN at 120 s, so that formulation was **not** used to claim an
exclusion. The independent one-hot SAT formulation passed the positive and
negative controls before the target was run.

## Scope and limitations

Excluded:

- one fixed **83-cycle** `V` (the progressive/cyclic update);
- fixed read heads for at most 37 plaintext symbols, with arbitrary keyed
  initial ordering absorbed into the cycle/head set;
- a common phase/start at time zero, as in the ledger's common-reset models;
- Frame A and, by the time-shift argument, Frame B.

Not excluded:

- a single fixed **non-cyclic** permutation `U` (a random library shuffle with
  multiple cycles);
- per-panel phase offsets or independent initial states;
- plaintext alphabets larger than 37, including `K = 83`;
- ordinary non-progressive GAK/XGAK updates, per-letter permutations, or other
  state-dependent mechanisms.

The proof is independent of the ledger's repeated-plaintext/isomorph alignment
assumptions. It does use the fixed time alignment and the single-cycle
progressive model.

## Runtime deviations and integrity notes

- The no-proof target run exceeded the frozen 120 s soft limit (162.77 s)
  because the pysat CaDiCaL interface raises `NotImplementedError` for
  `interrupt()`. This is preserved in `sat_target.json`.
- The proof rerun used a 600 s guard and completed in 170.37 s.
- The proof-generation Python process wrote the complete JSON and DRAT proof,
  then exited with Windows code `-1073740791` (`0xC0000409`) during native
  solver teardown. The DRAT proof was then checked to completion by a separate
  `drat-trim` process with exit 0 and `s VERIFIED`; this is recorded in
  `proof_check.json`.
- The large CNF and proof files were removed after hashing and verification.
  Their hashes and the verification receipt are retained.

## Ledger records

- **N2310** — frozen protocol before target runs.
- **N2311** — CP-SAT control failure (UNKNOWN, not exclusion).
- **N2312** — independent SAT calibration: tiny negative UNSAT; A/B K37
  plants SAT.
- **N2313** — target Frame A K37 SAT solver returned UNSAT; proof pending
  (conservative status).
- **N2314** — DRAT proof verified; proof-checked exclusion of the single-cycle
  progressive model for `K <= 37`.

## Artifacts and reproduction

- `PROTOCOL.md` — frozen model, falsifier, budgets, controls, split.
- `controls.json` / `sat_controls.json` — solver calibration.
- `sat_target.json` / `sat_target_proof.json` — target solver results.
- `proof_check.json` — DRAT verification receipt and hashes.
- `logs/` — CP-SAT and DRAT-check logs.

Reproduce the target with the frozen code:

```text
uv run --no-project --offline --with ortools --with python-sat python -B \
  experiments/progressive_xgak/sat_feasibility.py --mode target \
  --limit 600 --seed 2310 --proof
```

To regenerate the checker:

```text
uv run --no-project --offline --with ziglang python -m ziglang cc -O2 \
  -Dgetc_unlocked=getc experiments/ordered_unsat_proof/drat-trim.c \
  -o experiments/progressive_xgak/drat-trim.exe
```

**The puzzle remains unsolved.** The next natural tests are a single fixed
non-cyclic shuffle, per-panel phases, or a larger plaintext alphabet; the
single-rotor cyclic progressive cipher is not the Eyes mechanism within the
stated scope.
