# N383 — exact BPE grammar graph established; recovery still fails

The specified ordered-pass BPE has an exact pair-local canonical output language,
under the reachability premises in PROOF.md. For N382's frozen natural tokenizer,
the full graph forbids299 of6889 ordered token pairs, versus56 direct-parent
bans in the previous optimizer. Inherited boundary conditions matter: even the
single rule aa->z forbids az, although az was never a merged parent pair.

The constructive induction is independently checked by intermediate-alphabet
projections and literal re-encoding. Exhaustive output strings through length4
for35 reachable0..2merge grammars, plus32 additional3..5merge grammars, give
18,937 matched cases. All6889 natural-token pairs agree. The448 previously
exposed N382retained prefix maps also agree with their literal canonicality;
these are verification cases, not fresh predictions or added fitted candidates.

This permits exact grammar legality to be used INSIDE key search, not only as
a post-fit filter. The new test changes only the penalty mask to the full graph;
N382's grammar, source, token-LM, penalty20, native swap kernel,8starts250k/T15->.5
and selection rules remain fixed. The fitter's output-directory global alone
points to this experiment; the old experiment files and source are untouched.

Fresh natural prose at final20% TOKENoffsets18000/22000, key/carrier seeds382003/4,
gives two failed recovery cases:2/348 and55/348 reserved IDs, both noncanonical
over complete bodies. Both fail the required314/348+full-canonical threshold.
Actual Eyes and matched control fits were NOT RUN. Selected training scores
-3133.193 and-3174.281 remain far below postselection true-key scores-1740.669
and-1673.351. This is another demonstrated optimizer shortfall; it does not
exclude BPE, the supplied tokenizer or other grammars/languages. No retry.

Independent Counter/scalar/source audit PASS:56frozen merges/token table hashes,
32new-mask native/scalar objectives,16swap deltas,448new retained key scores and
forward canonicality checks, complete initialization/selection/freezes/output/
reserve metrics,2072source raw cells and exact hash bindings. It imports no
producer or optimizer. Not every stochastic draw, a global optimum or full
unknown-grammar recovery. Native session24368 reaped exit0; checker exit0.

All1036 canonical symbols unchanged; raw[0] external by hypothesis, train679/
reserve348 body tokens. Raw zero-based/header-inclusive/half-open; expanded
characters separate. All target/prose exposed, same-author held-out calibration,
not blind historical data. Fixed N370control structure retained and audited
through pinned prior evidence; no control fit or significance claim. No two-row
work reopened. Exact result/checker/independent projection-helper hashes in
check.json; all inputs/code/source/grammar hashes in result.json.

Useful outcome: a known ordered tokenizer can now be represented exactly as a
directed compatibility graph. Its hidden substitution is a graph-labeling
problem with language weights. Local swaps remain unreliable on that problem;
extra swaps or changed temperatures are not justified by these failed gates.
No Eyes plaintext, key or mechanism established. Goal remains active, unsolved.
