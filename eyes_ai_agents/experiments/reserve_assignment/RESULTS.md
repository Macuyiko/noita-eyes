# N41 — all eight conditional reserve-key recovery gates pass

**All eight fresh plants recover every normalized reserve position exactly,
with zero training errors and 346–348 of348 suffix residues in the frozen mask.**
The independent audit certifies and replays every one of3,200global assignments.

**The true initial top card was supplied in every fit.** This is a conditional
mechanical-key recovery result, not recovery of a full unknown key, a Noita
fit, a language result or plaintext. No target fitting is authorized by this
experiment, even though its gates pass.

## Model, reduction and frozen algorithm

The hypothesis selects a nonzero rank, swaps that card with top0, emits it,
then cyclically advances all82reserve positions by1 while keeping top fixed.
Each panel resets the same arbitrary83card deck. Twenty-six active selectors
correspond injectively to source letters. This is not an authenticated Noita
construction. N40 does not exclude this output-cycle-length1 architecture;
survival alone was no evidence of its historical use.

Given initial top H, ciphertext determines how initial-reserve tokens transfer
between cards. A token b selected at time t has rank `1+(q_b+t) mod82`.
Unknown q is a bijection of the82reserve positions. This exact reduction makes
all position costs separable for a fixed active mask; the whole remaining81x81
assignment can be optimized exactly rather than mutating local swaps.

The training-richest distinct-residue token anchors q=0. Its observed residues
are locked into the active mask. Alternate an exact global assignment with the
exact best26-residue mask containing the locked set. Each step minimizes the
integer number of outside-mask observations conditional on the other variable.
Both steps are checked for nonincreasing error. Backend matching ties use the
pinned SciPy version; no lexicographic-optimum claim is made. This is NOT the
original entropy objective or a rescue of N38's failed gates.

The protocol and implementation were frozen before preflight/full calibration.
The implementation pins fit seed2026102841+500+i; restart adds1000*r. No
initializer, anchor, mask, gate, source, matching method or budget was changed
after evaluation. `DERIVATION.md` proves the token/gauge/dual identities and
spells out their boundaries.

## Source, input and evaluation

Eight new1,036letter passages use offsets200000+1200*i in the pinned English
source. These are within already exposed language-training text, NOT an unseen
language holdout. No language model is loaded or scored. Source letters only
generate new mechanical keys and selector sequences. No plaintext or active
selector map is passed to fitting; H is the sole supplied key component.

All eight inputs are available. Every full raw corpus AND688cell training
prefix covers all83labels, and every initial-reserve token is observed in
training. No unavailable source/coverage retry or key completion is hidden.

Panel lengths are99,103,118,102,137,124,119,120,114. Train on each first
floor(2*n/3) cells,688total, including all first symbols; freeze the first
lowest-error state in restart/iteration order before evaluating348suffix cells.
Suffix token clocks retain their complete panel histories. Coordinates are
zero-based/header-inclusive/half-open. The sole Noita analysis corpus remains
all1,036symbols in unchanged `data/corpus.json`, loaded only for integrity and
length checks. All actual target data were exposed; no Noita forecast is made.

## Exact outcomes

All fits finish8restarts ×50alternations. All selected states have zero prefix
errors and82/82correct normalized reserve positions. The anchor accounts for
one fixed coordinate; the initial top is already supplied, not recovered.

| Plant | Supplied top H | Locked anchor residues | Selected restart / iteration | Suffix hits /348 | True training support |
|---:|---:|---:|---:|---:|---:|
| 0 | 16 | 11 | 0 /3 | 347 | 23 |
| 1 | 9 | 11 | 0 /2 | 346 | 23 |
| 2 | 76 | 13 | 0 /1 | 347 | 24 |
| 3 | 41 | 13 | 0 /2 | 347 | 24 |
| 4 | 79 | 12 | 0 /1 | 348 | 23 |
| 5 | 29 | 13 | 0 /1 | 348 | 23 |
| 6 | 74 | 12 | 0 /3 | 348 | 24 |
| 7 | 35 | 12 | 0 /1 | 348 | 25 |

Iterations and restarts are zero-based. Early zero error does NOT stop the
budget: all64restarts and3,200global assignments execute. There are3,038zero-
error iteration states, which are overlapping search states, not independent
replications. The producer records3.100900seconds for full fits/diagnostics.
No safety timeout occurs. All gates pass without a changed budget or seed.

True training support is only23–25 despite26supplied source selectors; suffix
letters can use previously unobserved residues. The selected26mask includes
arbitrary count-tied filler positions for some unseen residues. Consequently
even an exact mechanical q need not give348/348membership. No unseen residue
is assigned a plaintext letter, and membership is NOT character accuracy.

This test does not enumerate other global optima or establish key uniqueness
on Noita. Exact truth agreement is a synthetic recovery observation, not a
historical-key inference. No supplied-top-to-unknown-top extrapolation is made.

## Preflight and complete independent audit

All frozen preflight checks pass BEFORE full fits:

- 30,720degree5initial-deck/nonzero-input cases agree cell-for-cell with
  literal mechanics/token-clock decoding;16selector0/top-equal negatives
  are explicitly rejected.
- 128size2–6integer assignment matrices agree with exhaustive permutation
  minima. The independent dual certificate rejects an intentionally suboptimal
  2x2assignment as an additional arithmetic negative.
- 128degree9cost fixtures check every matrix entry and1,024direct q/mask
  error counts, token ownership, anchor locks and clocks.
- 32short whole-search trajectories,672global assignments total, independently
  verify every optimum/mask/error/monotonicity/selection/digest. A separate
  3×7fixture executes exactly21assignments. A zero-deadline fixture retains
  UNKNOWN with zero work.

The checker imports no producer/fitter/Hungarian backend. It independently
regenerates English/source plants with position tables, maintains inverse token
ownership, and constructs costs from literal occurrence lists rather than the
producer's matrix multiplication. For EACHof3,200stored whole-deck assignments
it builds an integer difference graph and verifies a matching primal/dual
equality; no negative improving cycle or floating tolerance is accepted.
Thus backend tie choices need not be recreated to certify their optimality.

Every subsequent histogram, locked-mask update, error count, monotonicity,
initial mask seed, ordered digest, complete budget, earliest-state selection,
gauge-normalized true key, suffix boundary and recovery gate is replayed and
matches. This audits the SAMEfrozen streams, not additional selected fits.

All128global raw-renaming checks transform the supplied H and the full physical
key, preserve complete raw streams up to bijection and reproduce every supplied
input selector. They are mechanical invariances, not fitted controls, optimizer
equivariance claims or statistical evidence for a Noita mechanism.

NumPy2.5.4andSciPy1.18.1are pinned; the result binds their actual numeric/backend
binaries by path and SHA256as well as all source/code/protocol/input/key hashes.
The independent audit validates the recorded binary bindings without importing
the matching backend. The original N38/N40artifact hashes remain preserved in
the new report's bindings. No old workspace code is used.

## Reproduce and hashes

```text
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/reserve_assignment/test_engine.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/reserve_assignment/run.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/reserve_assignment/check.py
uv run --no-project python -B verify.py
```

Original preflight/result/audit writers refuse overwriting. The result retains
every iteration rather than only a favorable final snapshot; the separate
audit does not overwrite its original pending-audit string.

- Preflight: `301311bc46f2687e77b997c67ad19dbaba8547fb9dd6ee6c2dc01f452d67128c`.
- Result: `ca21d1e16a4ceffc37bfb59def4474e0f7b9bdcc39cb6b7b65f8ab60b5c6ea4b`.
- Audit: `4e845ba9ed49be663526ce70ee798ce1aec7a23b95e020b838af682d69557cd7`.
- Canonical corpus: `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- English source: `922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
- Normalized letters: `3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.

After the reviewed N41 ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/55scoped entries. This checks baseline
consistency, not a Noita decryption or imported historical conclusions.

## Full objective audit and next required step

| Required deliverable | Actual evidence/status |
|---|---|
| Complete historical mechanism/key decoding all nine panels | Conditional synthetic reserve recovery with H GIVEN; no Noita fit. NOT ACHIEVED. |
| Independently meaningful full plaintext | No letters, language or Noita text recovered. NOT ACHIEVED. |
| Independent solution replay and distinguishing forecasts | Complete synthetic optimizer replay only. NOT ACHIEVED. |

The next substantive question is recovering an UNKNOWNinitial top plus reserve
key on fresh plants, with all top hypotheses receiving frozen matched budgets
and selection before suffix exposure. That needs a new protocol and full audit;
it is not licensed by this partial-key result alone. A translation stage and
support-matched target controls would still be required afterward. The complete
solving goal remains active, with no overall blocker.
