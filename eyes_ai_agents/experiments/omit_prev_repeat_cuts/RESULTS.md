# Repeat crossings limit OMIT_PREV startup mismatches to one cell

Across all 1,310 N1212 rule recipes at widths 27 and 37, **neither H5
nor W1S can have more than one initial slot mismatch** if the aligned
input ranks are equal. This covers all 82 nonzero strides in the
deduplicated eight-trigger catalogue.

After the first equal-slot read, the previous output cards occupy the
same slot after the common update. Equal ranks keep the read slots
aligned from there on. Because the two ciphertext windows are
isomorphic, a repeated label on one side repeats at the same position
on the other. If a dirty read pair recurred after alignment, both cards
would have shared one slot origin at the later read. Fixed deck labels
would force them to have shared that slot origin at the earlier read
too. This contradicts the earlier slot difference.

Accordingly, a candidate cut cannot separate two occurrences of any
label. The first permitted cut beyond one is 23 cells in H5 and 19
in W1S. A separate local search tests whether an all-different-slot
prefix of that length is possible, with arbitrary entry decks and
omitted slots. None of the 2,620 rule-window threshold cases reaches
its required length. There is no need to search longer startup
differences for these recipes.

## Evidence for the bound

- A direct finite check covers 46,792 five-step traces on four or five
  cards. All 27,112 isomorphic traces obey the cut condition. The grid
  includes 19,680 traces with a repeat crossing and a broken isomorphism.
- The N1215 Python implementation finishes both window bounds for 1,292
  recipes with its 100,000-node cap. The compiled local search resolves
  all 18 remaining cases. Those cases had capped in W1S only.
- The compiled search independently confirms all 2,620 threshold
  decisions in one batch. It was checked against the completed local
  maxima for five representative rules at two adjacent lengths and
  recovered a 19-cell positive control.

The target windows are W1[29:57) paired with E2[34:62), and W1[33:66)
paired with W1[63:96). Positions are zero-based and header-inclusive.
The local bounds allow more states than a full common-deck trace.
The complete native search for a common deck is checked separately.

## Catalogue result with every admissible startup length

| Read width | Excluded | Fitted | Capped |
|---|---:|---:|---:|
| 27 | 655 | 0 | 0 |
| 37 | 652 | 0 | 3 |
| Total | 1,307 | 0 | 3 |

The native model keeps all input rank ties and admits a different slot
on the first read of either window. The one-cell allowance covers every
startup length permitted by the observations for the tested recipes.
The control with a real first-cell H5 difference passed again in both
native phases.

The initial batch job completed 1,088 target cases. The supplement
completed 18, and the resumed batch tested another 108. An additional
81 width-27 recipes follow from completed width-37 negatives with
identical strides and exact trigger permutations. Raising the width
only allows more ranks. This deduction leaves out any rule whose
trigger changes with width. Fifteen N1215 statuses carry over, including
the tail-reversal cap. The final audit accounts for all 1,310 distinct
recipes. The first native launcher import selected the audit module
from a neighboring experiment. Fixing its import order allowed the
search to start. No target search had run before that fix.

The three unresolved rules are all at width 37. They are tail reversal
at stride 1, and milk-a plus rotation and three-pile plus rotation at
stride 2. This result assumes the N1212 rank-zero trigger, a single
deck reset before raw 1, and full H5 and W1S equal-rank words. Different
widths, update recipes, and plaintext alignment hypotheses remain open.
