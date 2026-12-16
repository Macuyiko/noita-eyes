# Guided arbitrary-chart swaps fail the first planted recovery gate

N823 tests the DIRECT nine-card stable-collection rule, not Naugam's cipher.
The frozen native heuristic completes all eight independent 200000-proposal
restarts (1.6 million proposals total); none gives a valid training chart.
All retained endpoints still use all83 noncollector heads, versus the41 cap,
and have136..168 total word-tie Hamming distance. This is not a cipher exclusion.

Same model and trimmed H1/H3/H5/S hypotheses as N821; arbitrary84-label chart,
common reset, no H2, numeric chart or language. Chart permutation swaps are
guided by currently broken head equalities or heads outside the most frequent41;
every proposal is fully rescored. A frozen entropy/tie/alphabet/collector score
and four temperature cycles per restart are specified in PLAN.md. No parameter
tuning, source key hint or reserve-based candidate selection.

Source0 seed823000 is external raw0,817prefix training/210reserve,86training
head ties,84full/train labels and37training heads. Source1 seed823001 is generated
and checked but its unknown fit is UNRUN. Both sources exactly match the
target's full ciphertext prefix topology and full declared input ties, as in
N821. Their stutter fixed-point profile is not matched. These are semantic
recovery controls, not statistical nulls or historic plaintext samples.

Eight native threads, seeds823100..823107, all terminate by their full proposal
budget before the shared60-second deadline; no timeouts. Source0 fit about3.4s;
producer total5.025s including scorer calibration. Native loops run through
ctypes with the GIL released. Compiler Zig0.16.0, optimized C DLL. No CP-SAT
or presolve is involved. Initial energies and all endpoint charts retained.
Best-energy endpoint5014.373, compared with2917.066 for the known source key;
an energy improvement is neither validity nor recovery.

No valid chart exists among these endpoints, so no chart/input renaming can be
frozen, no reserve forecast is made, and no actual Eyes fit is admitted. The
second unknown source and both actual framings remain UNRUN. Failure is scoped
to this frozen heuristic and budget; it is not an exhaustive chart-space result.

Independent audit PASS,1.628s:

- Regenerates both source keys/input colourings and replays all2063 physical
  source cells using N821's independent source checker.
- Independently scores256 charts (two known charts,254 fresh seeded random
  charts), checking native heads/states/histograms/top-head tie order/objectives.
  Independent card deletion/reinsertion implementation recomputes saved digests.
- Replays and scores all eight saved optimizer endpoints, validating their
  chart bijections, failed head/equality conditions, budgets, seeds and gate.
- Checks exact full input, source/key, code, DLL and validation artifact hashes.

The audit does not independently reproduce all accepted/rejected proposals or
claim the annealer has found global optima. All actual data/policies were exposed;
no blind historic prediction, p-value or language evidence is claimed.

Sole actual corpus: data/corpus.json, full1036 cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open; payload indices are
converted by adding the external flag. Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/direct_triple_guided/run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/direct_triple_guided/check.py
```

Next recovery work requires a materially different identifying constraint or
method; merely extending this annealing budget has no demonstrated payoff.
