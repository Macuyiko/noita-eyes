# Alphabet bounds when an eye always names the same selector

Assume a reversible machine on a finite state set. Every
input selector is available in every state and acts as a
permutation of the states. The emitted eye identifies that
selector independent of state, though different eyes can
identify the same selector. Assume the machine guarantees
no adjacent identical eyes. The guaranteed rule is a model
premise. Zero observed doubles alone does not establish it.

## Each selector has its own cycle coloring

Fix a selector p. Color each state by the eye emitted when
p is used there. Successive states on any cycle of p must
have different colors, since using p twice is allowed. A
fixed point is impossible. An even cycle needs two eyes
and an odd cycle needs three. Different selectors use
disjoint eye sets by the fixed-selector premise. If K is
the number of selectors and J have at least one odd cycle,
the output alphabet must contain at least 2K+J eyes.

With an odd number of states every selector has an odd
cycle, so the bound is 3K. A complete alphabet of 83 eyes
therefore allows at most 27 selectors in any odd-state
model of this kind, including five states. A 37-selector
odd-state machine needs at least 111 eyes, so at least 28
would be unseen in this corpus. With an even number of
states, a complete 83-eye, 37-selector machine can have
at most nine selectors with any odd cycle. The bounds
for even and odd orders are sharp on unrestricted data.
Use a full state cycle for each selector and color it with
two or three eyes as required, keeping selector palettes
disjoint.

## Consequences of the repeated-passage hypotheses

When two aligned positions use the same selector, their
eye labels must belong to the same selector palette. Pair
closure makes each connected component indivisible. With
a complete alphabet of 83 labels, one can upper-bound the
number of palettes by grouping these components with at
least two eyes per palette, or three for odd state count.
For the two-eye bound, keep the nonsingleton components
separate and pair the singleton labels. For the three-eye
bound, keep components of size at least three separate,
join singletons to size-two components first, and group
any remaining singletons in threes or size-two components
in pairs. These bounds ignore state and transition
realizability and hence can be optimistic.

Assuming the H3 alignment E4[68:102) to W4[71:105)
is equal input selects at most **36 selectors**, or
**26 on an odd state count**. It also requires at least
seven states, since one selector must emit seven distinct
eyes. Trimming the first aligned cell gives identical
bounds. Removing an arbitrary later equality can weaken
them. Of the 34 individual raw pair deletions from the
full alignment, 12 weaken the 36 bound to 37. For the
33 deletions after trimming, 13 weaken it to 37.

The eight N1091 passage hypotheses together merge 80
eyes into one palette and leave components of sizes one
and two. This requires at least 80 states, even if extra
eyes exist. If the alphabet is complete at 83, at most
two selectors remain possible. The result holds under
either first-cell policy and uses no ninth bridge. These
are consequences of equal-selector hypotheses, whose
truth is not established by the isomorphs.

## Five-state bigram test

In a five-state machine, the emitting and destination
states for each eye form disjoint equal-size sets, since
the eye's selector acts injectively and cannot emit that
eye immediately again. Each set has size one or two.
For a necessary bigram test, extend singleton sets to two
disjoint pairs. There are 30 such ordered pair types. Every
observed adjacent pair c,d requires an intersection
between c's destination set and d's emitting set.

The budget was one 35-second Glucose run for each full
target framing and each of two physical five-state control
keys. The latter use 27 selectors and exactly 83 output
labels. One control yields a feasible assignment of pair
types. The other control and both target runs return
UNKNOWN. These results supply no corpus exclusion from
the solver and no key recovery.

The audit independently replays both controls, checks the
pair-type library and its feasible assignment, verifies the
cycle coloring rule on all 321 derangements of two through
six states, and reconstructs the passage and pair-deletion
bounds. The only target is data/corpus.json, with all
1,036 cells loaded and raw 0 explicitly omitted in the
external bigram case. Data and selected alignments were
previously exposed. Coordinates are zero-based,
header-inclusive and half-open. There is no held-out
prediction or plaintext candidate.
