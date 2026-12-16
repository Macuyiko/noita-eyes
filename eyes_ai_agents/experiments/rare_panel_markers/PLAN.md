# N924 frequency-conditioned check of proposed markers 0 and 27

The proposed labels were selected from exposed discussion. Measure exact
counts and positions in all 1,036 cells and explicitly report the body
view. Freeze marker hypotheses before counting placements: occurrence
at most once per panel, and ending the panel as seen in the stored
reading. These do not represent all possible uses of a delimiter.

Calculate an exact reference probability for the first rule. Fix each
panel's length and its maximal literal shared opening with any other
panel, ignoring raw0 for shared-opening detection. Freeze all opening
positions and, in the inclusive analysis, all raw0 labels. In the
remaining unique tails, distribute the exact remaining counts of labels
0 and 27 uniformly over disjoint sets of positions, forbidding adjacent
copies of the same tracked label including the prefix boundary. All
other labels remain anonymous. Use the same spec separately for body and
inclusive views. Compute individual and joint probabilities of at-most-
once, plus one-label references for every other symbol whose total
matches either proposed label. This is an explicit marginal null, not
a generator for full Eye messages. It does not preserve all symbols'
counts or longer-distance recurrence. There is no statistical adjustment
that makes the posthoc observations independent.

Validate exact counts against exhaustive assignments on 64 small
seeded multi-panel fixtures and against an independent combinatorial
one-label calculation on the real data. No sampling, solver, key
recovery or language choice. Keep exact integer probabilities, raw
zero-based/header-inclusive coordinates, and all file/code hashes.
Falsify a literal end marker if a proposed occurrence is not a last
stored cell, and treat compatibility with a cyclic cut as unresolved.
Maximum 60 seconds for the exact screen, measured after each reference.
