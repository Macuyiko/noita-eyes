# Card lookahead adds no new interval beyond the three search orders

One-card lookahead increased the center-out witness counts from 15 to 18
on the uniform source, 20 to 22 on the biased source, and 16 to 17 on
the Eyes. Every new witness was already in the combined results of N919's
forward, reverse, and center-out searches. All 27 whole-body searches hit
the 100,000-node cap. The declared practical threshold was missed.

Each lookahead table tracks whether a card can follow its remaining
emission and non-emission times from each slot. The search checks both
sides of its interior deck. The tables relax interactions between cards.
The interval selection, cuts, expansion orders, and node caps exactly
match the earlier center-out arm. The earlier witnesses were reproduced
with the same first valid keys. Across the 36 Eyes intervals, the check
saved 91,145 visited nodes but took 21.537 seconds versus 1.14 for the
unpruned arm on this machine. The extra work per node outweighed the
savings here. These are exposed intervals and measured implementation
costs, without a claim about other languages or optimized implementations.

The producer checked 1,827 tiny pattern/cut decisions against exhaustive
input word enumeration and 229,179 viability tables against independent
physical-slot preimages. The separate audit checked 152,589 planted
card positions and replayed all 57 interval witnesses. The complete
1,036-cell corpus was loaded. Both controls use the full frozen N913
sources. Coordinates are raw zero-based, header-inclusive and half-open.
The result records source, baseline, code, key, and corpus hashes. The
full cipher and shared initial deck remain unresolved.
