# Three-phase selector lookups with every input available

The N1098 lookup gives each eye at most two selector
meanings across three clock phases. The saved tables use
37 selectors across the corpus. They have only (24,21,22)
and (24,27,26) selectors available in their individual
phases for the full and trimmed policies. A cipher in
which all inputs are always available needs all 37
selectors in each phase.

Assume the selector can be read from the eye and phase
alone, even if further hidden state decides which eye
to emit. The 83 observed eyes form the complete output
alphabet. A separate starting phase is allowed in each
panel. Impose the same eight exposed equal-selector
alignments as N1098. The sole target is the entire
1,036-cell corpus, with raw, zero-based, header-inclusive
coordinates and half-open intervals.

## Counting selector groups that cover all phases

For each starting-phase choice, take all 249 eye-phase
entries and join those forced equal by the alignments.
Each resulting component has one selector and touches
one, two or three phases. Assigning the same selector
to multiple components merges their phase coverage.
We therefore count the maximum number of disjoint groups
that cover all three phases.

A component already covering all phases forms its own
group. Among the remainder, take complementary single-
and double-phase components first. This is safe by
exchange. If a matching does not pair a complementary
single and double, the single may be unused or be
in a group of three singles. In the latter case, the
double may be unused or paired with a different double.
In the paired case the other double and the two remaining
singles still cover all phases after the exchange.
The remaining groups use triples of singles or pairs
of different double-phase types. The audit independently
tries every number of complementary matches and obtains
the same counts.

The aligned spans involve six panels. The three other
starting phases have no effect on these necessary
constraints. There are 243 relative choices on the six
panels, representing all 6,561 choices modulo a global
phase shift. The maximum is 36 selectors with the full
policy and 38 after first-cell trimming, before imposing
the two-meaning cap. Thus the full policy alone excludes
37 universally available selectors even with unlimited
meanings per eye.

## Two meanings reduce both ceilings to 35

Each policy has only one relevant offset choice with at
least 36 complete phase covers. In panel order E1, W1,
E2, E4, W4, E5 the phases are (0,0,0,2,0,2).

With trimming and 37 selectors, the three phases have
38, 39 and 38 forced components. Only one merge can
reduce the number of distinct selector names in phase
zero. Eyes 14 and 15 each occupy three different
components, all present in phase zero. The two triples
are disjoint. To give both eyes at most two meanings,
one must merge a pair from each triple. That needs two
merges and contradicts the available one.

The same capacity reasoning rules out 36 selectors in
both policies. In the full policy, eye 79 suffices. Its
three components all appear in phase two, which has
exactly 36 components and thus permits no merges. In
the trimmed policy, eyes 56, 68 and 77 suffice. The
audit tries all 27 ways to choose one pair to merge
per eye, and every way reduces at least one phase to
fewer than 36 names. Merging selector groups cannot
increase how many meanings an eye has, so a mechanism
with more than 36 would also furnish a 36-group
partition. The resulting upper bound is **35** in both
policies, with no claim that 35 is attainable.

We also quantify one way of keeping 37 after trimming.
There are 16 eyes with three forced components such
that every pair overlaps a phase. Merging a pair for
one of these eyes uses part of the aggregate budget
of four phase merges. Exhaustive search and an
independent enumeration of at most four component
joins show at most five of the 16 can be reduced to
two meanings. Thus **at least 11 eyes must have a third
meaning** for the trimmed 37-selector model with
universal availability. It is a lower bound on repairs,
with no 37-selector encoder exhibited.

## Hidden state and audit

Across all phase choices and either entry policy, at
least one selector would have to emit 43 distinct eyes
in a single phase. This requires at least 43 hidden
states at that phase, irrespective of the two-meaning
cap. If each selector permutes the states while always
advancing phase by one, the three phase layers have
equal size. That makes at least 129 states in the
phase-tracking machine.

The budget is the full finite phase census, exact
phase-cover packing and the checked component merges
on its surviving cases. All data and hypotheses were
previously exposed. An independent audit reconstructs
the eye-phase components from the corpus and checks
the coverage, witnesses and small contradictions.
No language, key or plaintext is inferred.
