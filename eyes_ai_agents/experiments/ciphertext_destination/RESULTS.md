# N395. Destinations selected by the emitted trigram

Every full139 switch case contradicts a destination that is a
function of the emitted card. In 16 cases card 26 is forced to
two different destination slots. In the other 16 cases cards 8
and 26 must use both the same and different destination slots.
P4_data likewise forces card 26 to use two different slots.
These equality certificates exclude the rule even with more
than two possible destinations. Independent graph reconstruction
checks the required raw-card equalities and inequalities.

For P4, three constant encodings of one common slot pass the
transport check. The only nonconstant one-digit predicate up to
complement that survives assigns a separate destination when the
first eye is 4. Reclosing after physically identifying the two
destination classes causes no collision or read-head overlap.
This is still a necessary check, with no full deck or plaintext.
The selection uses exposed data and assumes fixed symbol shuffles.
All 1036 cells were loaded, with raw zero external to the body.
The first run stopped on a list-key error in the repair branch.
That version is preserved and only the indexing was corrected.

## Correction

The mask 16 predicate tests for a leading base-5 digit of 4.
All 83 card values are 0 through 82, so the leading digit is
always at most 3. The predicate is constant on the full card
alphabet. The original enumeration treated predicates as
functions on all five digits at every position. It therefore
listed mask 16 as a separate encoding even though it is the
same one-destination rule on the actual domain. There is no
surviving genuinely two-destination one-digit rule in this test.
The full139 and P4_data exclusions are unaffected.
