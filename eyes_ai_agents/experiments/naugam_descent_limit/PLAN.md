# Fresh-source complete steepest descent diagnostic

N807 follows N806's demonstrated near-key repair. It does not extend, tune or
rerun the N806 trials. Freeze p83,D33,S8,K41, common reset, raw0 external,
no plaintext ties, same illegal-training-head count and lexicographic first
best single-transposition neighbour. Score all817 per-panel prefix reads;
reserve210. Load the full1036-cell analysis corpus. All target data and topology
were exposed previously; sources below are fresh and never optimized/resampled.

Generate sources807000/1 with a random initial deck and random distinct heads
on sibling edges of the full target-payload prefix trie. Require all83 labels
full, >=82 labels and all41 input heads in training, or abort (no repair).
Generate starts using RNG807100/1: two16-disjoint-swap perturbations and two
uniform random decks per source, always in that order. The latter receive no
planted-key information. The same selection/evaluation budget applies to both.
These are start-information controls, not ciphertext null controls.

Exhaust all3403 neighbours per accepted step; strictly decrease the integer
score, stop at zero or a certified single-swap local minimum. The initial score
is at most817 so817 improving steps suffice to reach zero; no artificial
eight-step comparison. Global elapsed budget180seconds checked before every
neighbour evaluation; unfinished work is budget-limited/unrun, not a local
minimum. No restart, annealing, plateau move, score change or actual Eyes fit.

Freeze each endpoint before reserve inspection. Exact key/source-head replay
and210 reserved cells are the recovery checks; training legality alone is not
key identification. Source0 is development diagnostic, source1 is fresh-source
evaluation with the same frozen algorithm. Two sources and starts within them
are not independent replications of the historical puzzle.

Falsifier: a positive-score exhaustive single-swap local minimum on a planted
source falsifies global convergence of this strict descent procedure, not the
cipher. Exact convergence from random starts on both sources would justify
a separately registered actual/control recovery trial. Independently regenerate
the sources/starts, replay saved paths and endpoint physics; for each asserted
local minimum rescore all3403 neighbours using independent literal physics.
Record input/key/code hashes, timings, and raw zero-based/header-inclusive/
half-open coordinates. Register outcome and verify baseline afterward.
