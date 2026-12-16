# Homophonic source screen with a shared codebook

Use the three-slot tree and the cached text placements remaining after
N1198's endpoint filter. Select raw 3, the least restrictive tested body
start. This covers both longer framings by projection. Retain all 536
placement/profile pairs, including any duplicate text across profiles.
There is one fixed character meaning per code. A character can use
multiple codes, and there are at most 41 codes available to the model.

Take every six-cell window containing a ciphertext lag-two, lag-three or
lag-four return. For each window enumerate every possible code-equality
pattern that refines the proposed character pattern. Use N996's finite
attachment forest enumeration for the entire window. If a returning card
has no repeated endpoint code inside its short interval the pattern is
impossible. Any remaining pattern uses at most five distinct codes, so the
local enumeration is complete with no time limit. Independently replay
positive local keys in the full physical tree.

Unify codes across windows, requiring the same code to have one meaning
everywhere. In a CP-SAT relaxation include all consecutive-card return
obligations at their endpoint codes. Count minimum extra codes over the
number of distinct text characters. Also require the component-capacity
bound after allowing for the maximum number of components that splitting
characters into aliases can create. Use one worker and three seconds
per small placement case, parallelizing independent instances. UNKNOWN
does not exclude. Exact relaxation exclusions do not need a shared chart.
For controls run the same filters on known N1003 input words after merging
their code meanings, using all nine physical ciphertext panels. Check
that the true code words remain admitted. Test exhaustive tiny pattern
and assignment oracles. No selected isomorph equality or language model
is added. All target rows come from the exposed data/corpus.json.

Separately revisit the N1198 Bible alignment's 20-cell contradiction.
Enumerate all distinct code partitions with exactly one extra code, by
splitting the occurrences of one character into two nonempty groups.
Use the exact replay model with arbitrary attachment chart and entry
deck, a 10-second cap per partition, 16 workers, and stop at a verified
physical witness. If a witness exists, a lower bound of one extra code
is tight for this interval. Then it is only a local compatibility result.
