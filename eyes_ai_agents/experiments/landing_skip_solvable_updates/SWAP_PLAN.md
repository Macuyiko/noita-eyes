# Capacity with one swapped translation

Keep the two-output landing-skip wrapper. All input maps
except one are translations on 83 ranks. The exceptional map
first swaps ranks 0 and 1, then adds u modulo 83. This covers
any single transposition of a translation up to affine
relabeling. Enumerate every u. From every older rank, record
translation codes that would collide with the exceptional
map under some distinct two-output state.

The compatible ordinary translations must form an independent
set on the doubling cycle, with zero included when allowed.
Compute exact capacity by a binary path/cycle recurrence.
Independently check every forbidden translation by literal
enumeration of all distinct states, and verify each selected
maximum book. Report the widest viable book and a concrete
noncommuting example. No fit of this model to the Eyes.
Exact code hashes and exposed full corpus scope are retained.
