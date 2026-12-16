# N35 — conditional prime-degree group constraint, not a plaintext claim

## Frozen question and exact model

Can the independently verified N04constant-window affine exclusion be lifted
to a statement about the permutation group of an ordinary83-card deck cipher?
This is a new conditional deduction, not another key/language fit or a change
to N04's evaluated windows. No group family is banned merely by prior failure.

Model:83distinct raw-labelled cards, ONEcommon initial deck D0and fixed
position permutations P_sselected by an operation/selector ID. Each symbol
permutes positions then emits the top card. Reset to D0for every panel; include
all first symbols. Let G=<P_s>. The canonical corpus visits all83cards.

ADDITIONALHYPOTHESES: the aligned selector words are identical in each of:

1. E2[39:71] / E2[74:106]
2. E4[57:90] / E5[58:91]
3. E4[68:102] / W4[71:105]

Coordinates zero-based/header-inclusive/half-open. The raw isomorphs are
observed; identical SELECTORwords are NOTobserved. Equal natural-language
words do not suffice if homophonic operation choices differ. The conclusion
must carry all three alignment hypotheses, the deck/reset model and the
classification trust dependency explicitly. No language is established.

## Deductions to prove/check

Use functions from positions to positions, D0from positions to raw cards.
For histories gA/gBbefore two equal selector words, their relative output map is

    m = D0 o gB o inverse(gA) o inverse(D0).

It belongs to the conjugate group D0 G inverse(D0) and is constant throughout
the word. Every emitted card belongs to D0(orbit_G(0)); visiting all83therefore
forces Gtransitive. Prime degree83then forces primitivity (block sizes divide83).

External proposed classification: GAPprimgrp commit
d156c77517883c8fc4f58d5e8f601a4bc9de8844 lists degree83as Prime1,Prime2,
Prime41,Prime82,Alt,Sym. Verify representation semantics, not names alone.
The first four must lie in AGL(1,83); the last two must contain A83.
With N04's exact rejection of a COMMONconjugate AGLaction on the SAMEthree
window relations, the conditional remaining alternative would be G>=A83.

This relies on external classification completeness. Cache/pin its exact
bytes and authoritative documentation/interpretation, identify any "believed
complete" qualifier. Tiny computations DO NOTindependently reprove the finite
simple group classification or degree83catalogue completeness. If source or
N04certificate checks fail, record UNKNOWNdependency, never an exclusion.

Large group does NOTmean complicated recipe/key: a cycle plus one adjacent
transposition generate S83. Supply a constructive check/counterexample rather
than using group order as key complexity, cryptanalytic hardness or authorship.
This may constrain a conjunction, but it cannot recover plaintext or identify
which of the unestablished premises is false/true.

## Falsifier, tests and budget before target deduction

Falsifiers: an error in the history/action or orbit lemmas; an additional
non-affine degree83transitive catalogue case not containing A83; wrong source
semantics/completeness; or failed N04independent proof validation.

No key/parameter search or likelihood fit, no Noita train/holdout forecast.
The whole target and N04relations were already exposed, retrospective only.
Sole Noita input data/corpus.json, ALL1036symbols loaded unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

Fixed tests/controls, seed2026102835:

- 64tiny n5/n7permutation-deck cases with known histories and common words;
  compute action from frozen keys/histories before predicting the word's second
  half. Independently verify literal deck and inverse-position formulations.
- At most32tiny group closures, degree<=7/order<=5040, check output orbit and
  transitivity. Include nontransitive cases; do not assume coverage implies
  transitivity if resets differ.
  Each gets a fixed128selector walk to check output containment in the0orbit;
  record actual coverage without requiring or resampling full coverage.
- Explicit n7GL(3,2)degree7example: a non-affine transitive group not containing
  A7exists. This NEGATIVEguards against claiming the proposed83-specific
  classification holds at every prime degree.
- 16different-reset n5cyclic examples demonstrating why a common D0is needed;
  16equal-character/different-selector examples where the constant window map
  fails, guarding the homophonic equality boundary.
- Check all82adjacent transpositions as conjugates of one swap by the83cycle,
  then factor/replay64fixed random83permutations by adjacent swaps. This is
  constructive S83generation, not enumeration of83!elements.
- 16GLOBALraw-label renamings of the full corpus preserve all equality/copy/
  isomorph contexts; verify source/action assertions are equivariant. They are
  invariance checks, not statistical nulls or independent positive replications.

Budget is the listed finite algebraic checks only. No restart/fit/selection
budget, parameter tuning, new window offsets, alignment closure or language
resources. N04's existing independent checker may be rerun ONCE as deterministic
proof verification, not a longer search; a timeout remains unverified in this
audit and must be retained. Preserve all original N01–N34files/outcomes.

## Evidence, independence and stop

Cache only relevant pinned GAPdata/library interpretation/documentation and
license/receipts; no foreign code is executed or installed. The old workspace
is not a dependency. Store exact corpus/source/code/certificate hashes and
coordinate conventions. Independent checker imports no N35runner/group builder:
verify physical deck actions, closure/orbit certificates, catalogue parsing,
negative cases, cycle/swap generation and actual N04dependency evidence.

Before any conclusion, explicitly list observations vs model-conditional
deductions vs hypotheses/trusted external classification. Append ledger and
run python -B verify.py. Goal completion still requires historical mechanism,
key, meaningful full9panel plaintext and distinguishing independent replay;
neither this theorem audit nor the green verifier supplies those deliverables.

### Pre-target implementation repair

The first preflight failed on tuple/list equality: the producer uses internal
permutation tuples while the independent checker consumes JSON lists. No target
deduction/report had run. Serialize/deserialize the preflight records through
JSON before calling the checker, exactly as the final artifact is consumed.
No algebra/check assertion, seed, budget, control or model was weakened/changed.
Rerun all preflight tests; the earlier failed invocation is not a passed gate.
