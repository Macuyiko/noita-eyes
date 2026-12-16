# Nested common head-word cores from a shared ciphertext prefix

Assume a common root with unique card labels, ordinary first inputs in a
fixed R disjoint from R+D+S, and the Naugam emit/swap/rotate rule. Consider
m panels with distinct first outputs. Afterwards their observed outputs
c1..ct agree and none belongs to those first outputs H.

There exist nested nonempty panel sets S1 superset S2 ... superset St
whose ENTIRE head words at raw[1:j+1) agree within Sj. S1 has all m panels.
At any later step a new shared label loses at most one panel, and a label
already seen in this shared prefix loses none. Consequently

    |Sj| >= max(1, m - (number_distinct(c1..cj) - 1)).

N874 proves S1: a shared second output cannot have been touched by either
first swap because another panel would then read it outside R. Thus all
panels read that card at the same second head. This uses UNIVERSAL absence
of doubles, not merely its observation in the nine messages.

For the induction, restrict to panels whose prior post-header input word
is common. The same position permutation U has been applied to each of
their post-first-swap decks: the update depends only on the selected head,
not the card identity. For any c outside H, no first swap actively emitted
it, and at most one first head a could passively touch it (a=rootpos(c)-D).
After those first updates c therefore has the same position in all but at
most one panel. Applying common U preserves this fact. If c is new, retain
the common-position panels and lose at most one. A singleton stays nonempty.

If c was already read at an earlier common head among the current panels,
its positions were equal then because the emitted labels and head matched.
Applying the inverse of the common prior update permutation shows its
post-first-swap positions equal in all those panels. Their common update
word preserves equality thereafter. No additional panel is lost when that
label repeats. This also explains why repeated letters alone cannot be
treated as fresh opportunities to discard another panel.

The result is stronger than unrelated per-column majority statements: one
nested set shares the WHOLE word. It does not identify its members or force
an arbitrary named pair equal. It is conditional on a specific mechanism,
not a general isomorph/PT implication, decryption, or independent CT signal.

Actual example: W2,E3,W3,E4,W4,E5 share raw[1:6)=[66,5,49,75,54], none
an initial label in that group. At least4 share their three-head word
raw[1:4), at least3 the four-head word[1:5), and at least2 the five-head
word[1:6), with nested survivors. Which panels survive is undetermined.
These are overlapping consequences of one observation, not replications.

The exclusion of initial labels is substantive: n11,D9,S3,R={0,2,4,6,8},
identity root and inputs[0,6,4]/[2,6,8]/[4,6,6] emit[0,3,0]/[2,3,0]/[4,3,0].
The new common third label is an initial label. There are three different
two-head words, breaking an unjustified two-panel bound. Dropping universal
no-doubles also invalidates the shared-second-head base (N874counterexample).
No general GAK/XGAK, free resets or nonce-first inference is made.
