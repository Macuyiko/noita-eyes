# Output palette width with two meanings per eye

Allow each eye to identify at most two selectors across
all states. For a selector, its palette is the set of
eyes it can emit. Ask how small the largest palette can
be if all eight N1098 passage alignments represent equal
inputs. No phase or reset mechanism is assumed. The sole
target is the full 1,036-cell corpus. All corpus cells
and all the alignments were previously exposed.

## A selector must be able to emit many different eyes

Take the transitive closure of the aligned positions.
Each resulting group of positions must use one selector,
whose palette contains every eye in the group. Remove
duplicate and contained requirements for this feasibility
test. There are 91 maximal eye sets in the full policy and
88 after first-cell trimming. The largest requirement
contains five eyes.

For an individual eye, the requirements that mention it
must fit into the union of at most two palettes, with each
requirement wholly inside one palette. The exact local
test requires width ten in either policy, witnessed by
eye 26. Applying the demands for every eye together
gives stronger bounds.

Take any three outstanding requirements containing the
same eye. At least two have to use the same palette.
Branch on every pair whose union fits the width, replacing
it by its union and removing any newly contained sets.
No branch can succeed if all three candidate unions are
too large. If no eye occurs in more than two outstanding
sets, the sets themselves give a cover.

| Policy | Certified minimum width | Verified cover with no selector count requirement | Verified 37-selector assignment |
|---|---:|---:|---:|
| Full | 14 | 15 | 47 |
| Trimmed | 12 | 16 | 47 |

The independent refutation traverses 6,953 states at
width 13 in the full policy and 21,650 states at width
11 in the trimmed policy. It rebuilds all sets from the
raw corpus and uses a separate set-based representation
for each branch. All closed widths below these follow by
monotonicity. A deterministic encoder with H states emits
at most H distinct eyes for any fixed selector. Thus the
width lower bounds also give conditional state lower
bounds without a phase assumption.

## Keeping all 37 selectors

The small unconstrained covers do not by themselves
leave enough spare eye memberships to extend to the
required number of selectors. We separately optimized
a few main palettes with a budget on their overlaps
and then added two-eye palettes from unused capacity.
Both resulting assignments have maximum width 47, use
every selector in the corpus, and retain all eight
alignments under the tested policy.

To make all selectors occur, match each palette to a
different eye from that palette and assign an untied
occurrence of that eye to it. Every eye has such an
single-eye position group in this corpus. The matching
exists because each palette contains at least two eyes
and each eye belongs to at most two palettes. All other
position groups are assigned to an eligible palette.
This is a selector assignment, with no claim of a
state machine implementing it.

The primary search budget was 50,000 visited states per
width. The alternate whole-eye bipartition search used
16,000 states per case. The direct 37-slot CP-SAT tests
at widths 16 and 20 all entered active search, used 16
workers and 12 seconds each, and returned UNKNOWN. The
constructive few-palette runs used 16 workers and seven
seconds per case. No cap is interpreted as an exclusion.

The audit checks the full position groups, code and input
hashes, local bounds, the exact refutations, and every
saved assignment. Coordinates are zero-based,
header-inclusive and half-open. No held-out prediction,
reversible encoder, key or plaintext is supplied.
