# N117 phaseA: interacting arbitrary-deck state correctness and cost

Read baseline, M01 and N08/N13/N14/N113/N116ledger plus N08protocol/results.
All8N08random-deck plants failed16million serial independent proposals; true full
keys scored better afterward. N113finite17bitPMprior calibrated7/8but Noita full
readings incoherent/N116; neither result excludes arbitrary-deck endpoint models.

NEW INFERENCE: interacting population annealing, not independent extra starts:
arbitrary83card permutation Q plus shared82rank-to-character F, MTFselectedrank
>=1, initial reset before each bodyfull[1:n), firstsymbols retained unmodeled.
Same conditional cipher as N113but unrestricted Q, not source-established model.
Reverse-Q/complement gives the endpoint gauge, not independent evidence. No cribs,
initialqtruth, codebook letters or planted language inputs in this phase.

Each population epoch systematic-resamples CURRENTstates with weights
exp((1/Tnew-1/Told)*(freshscore-maxscore)), then10000Metropolis proposals/particle
at Tnew. Tboundaries exponential15->.5over Eepochs. Independent fresh nonzero RNG
per offspring prevents identical cloned trajectories. Keep best q/F separately
from current and globally across all epochs before/after resampling. Full fresh
scores, not accumulated deltas, choose weights/winners. Initialization: uniform
random q conditional on legal nonzero opening ranks; unigram-drawn F. This is a
heuristic optimizer, not a claimed exact posterior/Boltzmann sample because init
and finite mixing are not equilibrated. N08vsN117changes coordination, breadth,
budget/hardware; no isolated causal claim about resampling effectiveness.

Proposal: fixed5xorshift32draws EVERYstep, no-op included. r1%100<45 selects
adjacent qswap at r2%82. Otherwise Ffirst=r2%82; if r3%10<8 reassign to r4%A,
else swap Fwith second=r4%82. U=(r5+.5)/2^32. qswap changes at most1first-code
perpanel (M01); illegal rank0 opening rejected. Accepted/rejected membership,
monograms, fullgramcache, current/best q/F and RNG independently checked. Use
FP64withoutfastmath/FMA, full-window evaluation rather than static memberships
that become invalid when qchanges. Own warp-per-particle CUDA; <=1000steps/launch.
No game/creator code execution, oldworkspace dependency, Noita language fitting
or inherited successful mechanism/key is permitted.

PHASEA checks: random raw streams/no adjacent doubles, small and679long layouts,
random normalized quad weights (no language), alphabets3/8/27. Independent literal
MTF CPU full recomputation of every proposal/score/acceptance/state/RNG and best
freshscore, split-launch/warm/resampling continuation, all move/invalid/no-op
categories. Separate systematic-resampling CDF oracle incl known vectors/clones.
Hash code/environment and record exact coverage; preserve failures/corrections.

COST RULE frozen before calibration: benchmark8192particles679cells652gramsA27,
10000proposals in10launches plus fresh-score/resample refresh cost. Evaluate these
predeclared cost choices in order:8192x128epochs,4096x128epochs,4096x32epochs. Choose
first extrapolated total<=600s; if none STOPresourceUNKNOWN. Measure4096separately
only if needed. Epoch cost includes freshscore andresampling; equal frozen chosen
budget for future plants/actual/controls. Worker900wall/parent1000ownedtree cap;
one GPUfit atonce. No search-budget change from language-recovery outcome.

AFTERphaseA, write a full recovery/evaluation protocol BEFORE generating/fitting
language: fresh random q/F/carrierkeys, source-length preflight, at least first2
English-space positives>=90%prefix+suffix+constantbaseline before anyactual,
matched pattern-preserving controls with same selection budget, retrospective
679prefix348suffix/all1036retained. Arbitrary q absorbs global raw renaming, so
global bijections are EQUIVALENTmodels and cannot provide identifying negative
controls. Design controls that preserve relevant repeats/copies without assuming
equivalent renaming breaks q; if unable to justify them, no target significance
claim/family exclusion. Positive capability remains a legitimate first question.

Sole actual corpus (NOTfit inphaseA): data/corpus.json full1036SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Allpositionszero-based/header-inclusive/half-open; bodyb=fullb+1. No new actual
holdout exists. PhaseA success is numerical/cost evidence, not key/plaintext or
language admission. Ledger afterward; baseline verify before baseline claims.
