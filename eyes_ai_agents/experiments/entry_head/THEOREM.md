# Why the starting heads belong to the same correspondence

Write the two initial decks as bijections A,B from positions to raw labels.
Let H=B composed with A inverse, a permutation of labels. Applying a position
permutation P replaces the decks by A composed with P and B composed with P
(or both with P inverse under the alternative movement convention). Their
relative label map remains H, since the common P cancels.

Before any move, H(A(0))=B(0). After each prefix of the same move word, H also
maps the first deck's position0 output to the second's. Consequently the entry
heads plus all emissions have one injective label correspondence.

In the emit-after-permute ordinary model, the previous ciphertext cell IS the
entry head because emitting does not change the deck, and no separate head-
changing step occurs before the next modeled operation. The word itself may
follow different histories and initial decks; this argument does not assume
the same reset. For starts>0, prepend the preceding ciphertext cell to both
windows. Failure of a partial bijection is an exact contradiction of identical
position-move words under this model.

Limits: equal plaintext need not mean equal moves under homophonic or state-
dependent operation choice. A position-dependent observation rule, a separate
unmodeled head update, or emit-before-move alignment needs a different argument.
This theorem is not a general deck-cipher or plaintext-repeat exclusion.
