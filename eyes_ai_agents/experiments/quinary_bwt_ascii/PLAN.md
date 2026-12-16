# Direct ASCII through a stripped-marker BWT on eye directions

The input is printable ASCII 32–126. Subtract 32 and represent each
character as three quinary digits. The five digits have an unknown
shared bijection to direction names. Append one distinct marker,
perform cyclic BWT using any of the 720 orders of the five directions
and marker, then strip the marker and group into trigrams. The stored
trigrams may use any fixed permutation of their three axes and either
panel traversal direction.

Use both interpretations of raw 0. In the external interpretation
raw 0 is opaque and imposes no restriction on the marker insertion
index. In both interpretations try every possible index independently
in each panel. Exhaust the finite family with no plaintext scoring.
Require a full one-cycle inverse and every decoded triple in 0–94.
All nine panels share the layout, BWT collation and digit names.

Test the first seven panels cumulatively and retain settings before
evaluating the last two. The target was previously examined. Test two
physical prose controls, one for each shape, using a fixed rendering
key and actual sorted rotations. The scanner should retain the
generating setting and marker placement on W4/E5. The printable
predicate cannot distinguish the six permutations of low digits
0–2, so exact plaintext uniqueness requires a further constraint.
Also run one global label-renaming control retaining the opening
and first-symbol labels. The two physical controls match panel
lengths but are not restricted to trigram labels 0–82.
