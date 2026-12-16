# Shared-run splits and asymmetric prior use

The fixed scan counts each panel/position at most once.
It finds 18 split events after at least four aligned
literal matches in raw[1:50). Four events use a symbol
previously present in exactly one qualifying panel:

| Event | Symbol | Earlier occurrence |
| --- | ---: | --- |
| E1 raw25 | 80 | W1 raw0 |
| E1 raw33 | 40 | E1 raw27 |
| E4 raw21 | 77 | W4 raw0 |
| E5 raw21 | 33 | E5 raw0 |

Ten of 128 conditional controls score at least four.
Their score histogram is 1:7, 2:66, 3:45, 4:8, 5:2.
Each has a distinct scored view. Relabeling preserves
each panel's exact symbol counts and repeat pattern,
its first cell, and the entire aligned equality mask
including the literal labels at equal positions.
Removing raw0 from the history leaves one actual hit.
In that diagnostic, 125 controls score at least one.
The conditional walks are nonuniform and the examples
were already known. These are descriptive comparisons,
without a probability for the same-plaintext hypothesis.
The first synthetic fixture accidentally made two
split symbols equal. Correcting its second tail value
validated own-only and other-only cases before targets.

## Fixed-head XGAK consequences

On any unchanged-input run, all panels observe the same
sequence of abstract slots transported from the run's
entry deck. Therefore every pair of positions with
inconsistent repeat status forces a nonunanimous input
somewhere in their closed interval. The exact minimum
hitting-set sizes for raw[1:50) are:

| Cohort | Independent resets | Shared reset |
| --- | ---: | ---: |
| E1/W1/E2 | 4 | 4 |
| W2/W3 | 4 | 5 |
| E4/W4/E5 | 3 | 3 |

With shared reset the first differing body output forces
a nonunanimous input at raw25, raw6 and raw21 respectively.
With independent resets those exact locations are not
forced by the interval relaxation. Including raw0 and
imposing shared reset gives minima 5, 5 and 4, including
the first cell in all three. These are necessary bounds
on aligned input columns under fixed-head XGAK, without
proving a realizable key, exact plaintext edit distance,
or any broader family exclusion.

An independent control and event audit passed. Exhaustive
tiny cases, disjoint-interval lower certificates, and
explicit hitting sets checked the interval calculation.
All 1036 cells loaded, previously exposed, zero-based
header-inclusive coordinates. Inputs and code hashed
in result.json, audit.json and xgak_result.json.
