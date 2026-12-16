# N667: observable card transport through equal input words

Keep N666's physical model/split/assumptions: D33,S8,K41,83 unique cards,
arbitrary shared initial deck, raw0 external, three primary trimmed head-word
hypotheses,667 training cells and360 reserve cells.16 workers, seed667,
600 nominal total seconds per fit, first key/no hints. No offsets/window,
language, readout or equality-policy search. All target data exposed before.

Add ONLY a logical consequence of the existing word hypotheses. Before the
first common input (window offset1), two physical decks differ by one card-name
permutation. Identical position updates preserve that permutation through the
word. Output pairs at offsets1..L-1 fix its observed partial card map. Every
mapped card pair therefore has equal PHYSICAL positions at each aligned frame
before inputs offsets1..L-1 and after the last input (frames1..L). Do not impose
the relation before the untied entry input or use offset0's output in the map.

Retained coordinates t correspond to raw t+1. Existing model variables are
unrotated positions a; physical position is(a+t*S) mod83. Thus linked variables
obey aB=(aA+(tA-tB)*S) mod83. Only existing live-card states are linked; no
unobserved map completion or new tracking horizon. Union physical-equivalence
classes, intersect their rotated domains, and alternate this with the existing
safe trie transition propagation to a fixed point. Detect same-node different-
card collisions or empty domains as exact necessary contradictions, not timeout.
Native model adds spanning modular equalities and unary domain cuts, leaving
the exact base chronology unchanged.

Before large fitting:12 tiny cases (8 copied-word positives,4 forced-double
negatives) over5/7 cards. Enumerate EVERY initial key; all keys satisfying base
head ties must satisfy all added frame relations and survive domain cuts.
Native feasibility must agree with the exhaustive oracle. Check literal known
source positions in every class/domain before recovery. No source key enters
recovery hints or constraint choice.

Fresh source667000 uses frozen N666's direct random/greedy head generation
algorithm with a new fixed seed, full target prefix topology and copied input
words. No optimizer/resampling/coverage repair. Require full83 output coverage,
training>=82 outputs and41 heads; otherwise stop, no replacement. Full topology
including reserve is exposed structural conditioning, not historical holdout.

Freeze first source key, then training-only bijective input-name alignment,
then require all360 reserve head predictions exactly and physical validity.
UNKNOWN/mismatch/source failure stops actual native admission. Same configuration
for actual training if source passes; actual replay is retrospective compatibility,
not plaintext. Native INFEASIBLE needs independent certificate for exclusion.

Audit derives observed maps/frame endpoints independently, regenerates source,
checks tiny solution preservation, known-state relations/domains and any returned
key/alignment/prediction. Record base versus pruned domain profiles without
calling domain products identified key bits; changes in source prevent causal
runtime comparison with N666. Pin all corpus/source/input/key/code/plan/model
hashes and add concise ledger. Preserve N666 UNKNOWN as recorded.
