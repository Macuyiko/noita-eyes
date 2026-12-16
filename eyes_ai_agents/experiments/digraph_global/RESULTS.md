# N367 — global character moves do not recover learned digraph plants

Both fresh synthetic recoveries fail the frozen90% reserved-character gate:
231/696 correct each (33.2%). Actual Eyes and control fits are UNRUN_GATE,
not pending or excluded. This is a failed search method, not evidence against
the digraph model, either language generally, or any decoded plaintext.

New method: alternate N347's one-label full-pair heat bath with global character
transpositions across all166 endpoints. Each global move preserves endpoint
equality partition and83 distinct pairs while coordinating many codewords.
Cipher, codeword inventory hypothesis, initializer, language model and objective
stay unchanged. No post-failure tuning, extra starts/sweeps or other variants.

| Fresh plant | Reserved chars /696 | Correct blocks /348 | Selected training score | True key score, after selection |
|---|---:|---:|---:|---:|
|367001|231|66|-3251.788448|-2089.352746|
|367002|231|61|-3020.414975|-2000.300995|

True keys score much higher: optimization failed to find known better states.
This does not establish uniqueness/global optimality or exclude another recovery
method. The two sources are model-generated from exposed quad probabilities,
not natural prose or independent authors. Pool/key/carrier streams are fresh;
no coverage filtering, source replacement or resampling. All nine raw panel
lengths match the sole1036-cell corpus. Each training stream uses72 of83 raw
labels; full streams use74/75. The actual Eyes training uses83. This coverage
mismatch limits calibration applicability; no rare-label conditioning was added.

A disclosed post-selection diagnostic bounds how well ANY global renaming could
repair each selected reserved output. For each predicted character, allow it
to map to whichever true character occurs most in its confusion row; summing
those row maxima gives389/696 and375/696. Even this relaxed non-bijective
oracle cannot reach627/696. Thus those selected endpoint groupings need changes
beyond renaming letters. This is a statement about the two frozen candidates,
not all keys or the Eyes; synthetic truth was used after selection, no refit.
See DIAGNOSTIC_NOTE.md and the saved confusion matrices in check.json.

Two fits/16 starts completed normally. Each start has16 sweeps,83 full-pair
conditionals and666 global proposals per sweep:27,346,176 legal pair scores,
170,496 global proposals overall.21,041 Metropolis acceptances include possible
zero-delta moves and do not measure useful exploration. More work than N347
was done with different fresh keys: no equal-work or causal performance claim.
The actual/control pair was forbidden by the predeclared admission gate.

Unchanged model: shared raw label -> unique nonoverlapping two-character block
from English37 lowercase/digits/space. Raw[0] is external;1027 body blocks2054
characters. Per-panel raw[1:floor(2n/3)) trains679blocks1358chars, with348blocks
696chars reserved. Parameters select only on training; selected key is written
before reserved scoring. Whole target already exposed, no historical blind test.
The quad+KL objective is a heuristic, not normalized restricted-pool likelihood.
Nominal ordered83-distinct-pair key cost is about861.11bits before sources,
selection, codec and other costs; none of this identifies an intended key.

Independent audit: two complete666 global-delta vectors (1332 scores) against
literal rescoring; complete Counter language-table hash reconstruction via the
pinned independent N355 helper; fresh pool/carrier/IV randomness and2072 full
fixture raw cells; all544 retained best/final/stage maps, scalar scores,
training selection within1e-6, freezes, complete outputs, accuracy, budgets and
gate. It does not replay every heat-bath/Metropolis draw or certify a global
optimum. Existing N347 conditional routine is reused and hash-bound, not newly
audited. N242 control is checked to differ in relevant raw3gram contexts;
it was prepared but not fitted. No statistical control rank or p-value exists.

An import-path failure occurred before preflight or fits. run_initial.py and
SETUP_NOTE.md preserve it; a small layout helper was copied locally rather
than importing a producer with a bare-module import. No model, seed, plan,
budget or evaluated result changed. Corrected producer session2738 exited0;
independent checker PASS. A later checker-only printing change omitted large
confusion matrices from console output; full matrices remain saved.

Exact corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`41c34dd5debf0d8d0e0afc180b5e5a7cd9487639fa0002124c5addb00645e4fa`.
Source/model/key/code/input hashes are in result.json and check.json. Raw
coordinates zero-based/header-inclusive/half-open; expanded body position
2*(rawposition-1). Old workspace unexecuted. Full puzzle remains unsolved.

The diagnostic rules out fixing these selected candidates by global renaming
alone. Park this unchanged search; a next recovery method would need a justified
way to infer coordinated endpoint identity groups, not more transposition sweeps.
