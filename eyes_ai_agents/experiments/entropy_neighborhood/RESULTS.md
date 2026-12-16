# N37 — all frozen points are strict single-swap local maxima

**All54,448neighbors have strictly lower training entropy-objective values
than their frozen base keys.** This holds for all8N36selected wrong keys AND
all8known true keys, in both neighborhoods. There are NOequal-score or improving
moves. The omitted-anchor-move explanation is not supported at these points.

This is a POST-evaluation exact diagnosis of N36's unconstrained entropy
landscape, not a repaired fit or a cipher result. No key was updated, no new
optimizer/Noita/translation/language fit occurred, and no suffix was evaluated.
N36's eight failed recovery gates remain unchanged.

## Frozen question and inputs

N36's selected qmatch only2–5of83positions and use67–72increments rather than
the required<=26. Its true keys score647–716nats higher on training. Before
another recovery method, N37asks whether the selected points admit an improving
single swap, including swaps N36omitted by fixing q0/q1, and whether truth itself
is a local maximum. All underlying data and outcomes were already exposed.

Use the EXACTeight N36synthetic plants and original selected/true normalized
keys. All688training cells per plant are retained, including reset0->first
edges. The348suffix cells are neither scored nor used for candidate selection.
Coordinates are zero-based/header-inclusive/half-open. Canonical Noita
`data/corpus.json`, all1,036symbols, is loaded unchanged for integrity/shape
checks only, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
No Noita qfit or plaintext inference is performed.

The selected points ALREADYviolate the26increment cap. Their neighborhood is
therefore not a neighborhood of compatible26character deterministic-autokey
keys. N37does not retrospectively turn them into compatibility witnesses.

## Exact arithmetic and move scope

For each of16fixed states, evaluate every unordered raw-label transposition
(a,b)and then affine-normalize q0=0,q1=1:

- 3,240fixed-anchor moves among labels2..82;
- 163moves touching raw0or1;
- 3,403distinct canonical neighbors at83, none equal to the base.

Compare `prod(n_d**n_d)`as a Pythoninteger, not floating entropy tolerances.
Since log is strictly increasing, this exactly compares N36's
`sum(n_d*log(n_d))`, including ties. Physical-wheel histograms before and after
normalization agree under multiplicative bin relabeling. Every ordered
neighbor record is hashed, and all counts/products/extrema/support ranges and
maximizing pairs are retained. Candidate neighbors are not adopted or exported
as replacement fitted keys. Nat displays below are only approximate descriptions
of exact integer comparisons.

`GAUGE_PROOF.md` gives the elementary proof:

- Affine normalization is a unique representative, not removal of any possible
  affine-equivalent key. N36's fixed-anchor swaps still connect the whole81!
  normalized key space; missing moves could only alter paths/neighborhoods.
- Two distinct transpositions cannot give the same canonical neighbor at83:
  their product fixes>=79points, while a nonidentity affine map fixes<=1.
- This uniqueness argument fails at degree5, where the tiny oracle explicitly
  retains duplicated canonical neighbors.

## Actual exhaustive results

Every row below has0better/0equalmoves in BOTHclasses, for both the selected
and true key. Thus all16states are strict local maxima in the COMPLETEsingle-
transposition quotient neighborhood, not merely N36's restricted moves.

| Plant | Selected: closest fixed-anchor loss | Selected: closest anchor-touching loss | Truth: closest loss across both classes |
|---:|---:|---:|---:|
| 0 | 0.210073 | 11.463691 | 22.687107 |
| 1 | 0.068699 | 9.106655 | 24.645875 |
| 2 | 0.192902 | 2.490355 | 27.526920 |
| 3 | 0.159421 | 7.193043 | 23.463496 |
| 4 | 0.303474 | 3.193875 | 26.824628 |
| 5 | 0.398387 | 0.596895 | 18.736910 |
| 6 | 1.546739 | 8.323674 | 24.984551 |
| 7 | 0.237053 | 13.962662 | 19.495588 |

Losses are nats for the smallest immediate decrease, not a measured global
escape barrier or a lower bound on required runtime. N36's annealer already
allowed downhill moves; this is not proof that more time, restarts, higher
temperatures or one particular nonlocal method must succeed/fail.

All selected-key neighbors still use at least65increments, far above26. In
7/8true-key cases every single-swap neighbor uses>26increments; plant0has
neighbors with26. This is a descriptive exact support property of these fixed
finite instances, not a preregistered new gate, cipher exclusion or proof that
the known key is uniquely identified globally.

The wrong and true keys are DISTINCTlocal maxima separated by a large objective
gap already recorded in N36. The complete neighborhood test establishes neither
that truth is globally optimal nor that all improving multi-label moves are absent.
No plateau-walk explanation applies to these IMMEDIATEneighbors because ties
are absent, but no larger-path/landscape enumeration was performed.

## Preflight, controls and independence

Before the full diagnosis, test all6normalized qfor each of63non-self-loop N36
tiny graphs:378states x10moves=3,780moves. Complete enumeration of all5!keys
independently verifies quotient membership/normalization and exact products.
The test retains1,890duplicated canonical moves. The original self-loop tiny
negative remains infeasible for nonzero increments; it was not silently fitted.
All preflight checks passed, with no parameter changes or repairs.

Every selected/true state gets the SAME3,403neighbor enumeration on the SAME
raw prefix. Thus raw equality/copy/edge structure is held literally fixed;
these are paired known-key controls, not statistical nulls or independent Noita
replications. No original gate, seed, passage, key, score or output was replaced.

The producer uses literal physical-wheel movement through the raw sequence.
The independent checker imports no N37producer/neighborhood code or N36fitter;
it computes a weighted directed-edge histogram and updates only incident
edges for each move. It verifies all normalized histograms, exact products,
better/equal/worse counts, maximum products/pairs, support ranges, distinct-key
counts and ordered-neighbor digests. It independently checks the source/key
bindings and all tiny cases. All54,448comparisons pass. Original N36result/audit
hashes remain unchanged.

## Reproduce and hashes

```text
uv run --no-project --with numpy python -B experiments/entropy_neighborhood/test_engine.py
uv run --no-project --with numpy python -B experiments/entropy_neighborhood/run.py
uv run --no-project --with numpy python -B experiments/entropy_neighborhood/check.py
uv run --no-project python -B verify.py
```

The original result writer refuses to overwrite its file. The literal full
diagnosis records29.722586seconds; there is no stochastic fitting/restart budget.
The separate audit records validation without changing the original result's
pending-audit status string.

- N37result SHA256:
  `75223077c3f692abd879d99cddea76db23290bab84f2293a7b38178e4804a78f`.
- Independent N37audit SHA256:
  `44990497ef2b6684b0bd82870189e1547a69b011984e00525ea5f703e79c4fe9`.
- Preserved N36result SHA256:
  `b7c1b09f3cdd955b1fd930dc3e694386560c4d796db98db5e5814435757aaf4c`.
- Preserved N36audit SHA256:
  `9bcebb1544ae99f9fdb0dbc59baa42a171ae8abb06a9ac07e17ec49eb22d4afa`.

After the reviewed ledgerN37addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/51scoped ledger entries. This checks
baseline integrity, not global optimization or decryption.

## Full solve audit

| Required deliverable | Evidence/status |
|---|---|
| Historical mechanism/key decoding all9Noita panels | No Noita fit or new key. Fixed synthetic states only. NOT ACHIEVED. |
| Independently supported meaningful full plaintext | No Noita plaintext/language established. NOT ACHIEVED. |
| Independent solution replay/distinguishing prediction | Exact optimization-landscape audit only, no solution forecasts. NOT ACHIEVED. |

N37rules out a specific local diagnosis at the tested points, not a cipher.
The next recovery method needs genuinely coordinated moves or independent
construction information, not a claim that adding the omitted single swaps
repairs N36. The full solving goal remains active without an overall blocker.
