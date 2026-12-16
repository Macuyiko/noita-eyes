# Constant-shift moving alphabet: a support bound from non-input card order

Exploratory NEW83-symbol generalization of Hutton version1 with a one-character
periodic keyword, NOT a creator clue or the literal published26letter/default
version2 scheme. Source JS explicitly has v1 password shift only; v2 adds the
current first alphabet letter. Retain primary author challenge PDF and the
implementer's code as source observations, never execute/import them.

Model:83distinct labelled cards form one unknown circular alphabet. Input cardp
belongs to one fixed unknown setS. Encrypt by emitting the cardc one position
clockwise from p, then swapping adjacentp,c. Each panel resets to the SAME
unknown circle and uses sameS. Any fixed nonzero shiftK is equivalent when
initial order arbitrary, since83prime makes steppingK a single83cycle. Zero
shift emits input unchanged and is separately bounded by observed alphabet.
Caps|S|<=26,37,41 fixed before evaluation; no language/dictionary mapping.
Two explicit framings: h0allfirstordinary; h1firstexternalmetadata/bodyreset.
No IV state mutation, periodic varying shifts, front-card offset (v2), hidden
extra cards, independent panel circles or homophonic input-card selection.

Non-S cards ('holes') can move one step anticlockwise only when emitted; they
never pass eachother. Let N_a(t) be occurrences of holea emitted up to a prefix
in a panel. Its unwrapped position is x_a(0)-N_a(t). If holeb follows holea,
their fixed initial gapd_ab must satisfy
    d_ab >= w_ab = 1+max_panel,prefix(N_b-N_a).
All initial gaps on the true hole cycle sum83. Compute w for every ordered
distinct card pair, with initial zero counts included. This is a necessary
constraint, not a complete decoder.

For each lambda0..83, solve83x83 minimum-cost assignment with diagonal cost
lambda (skip thatcard as an input card) and offdiagonal costw_ab. The true
hole cycle plus diagonalS is a feasible assignment of cost<=83+lambda*|S|.
If exact assignment optimumD_lambda>83+lambda*cap, that cap is impossible.
Report max_lambda ceil((D_lambda-83)/lambda) for positive lambda as a necessary
input-support lower bound. Multiple offdiagonal cycles are allowed by the
relaxation: surviving caps UNKNOWN, not compatibility/key/language recovery.
Verify integer Hungarian dual certificates (u+v<=cost, all matched tight), so
exclusions don't rely on a heuristic or unverified solver status.

Solefull1036data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Use ONLY full[h:floor(2*n/3)) perpanel:688h0/679h1,348reserve cells unused.
Raw0based/headerinclusive/halfopen; all target preexposed/no blind holdout.
Budgetall84lambda for both framings on actual AND N242 segmented-copy/bigram
control, same full procedure. This is an exact-mechanism comparison, NOT a
statistical null/pvalue; controls preserve known context but need not bounds.

Before actual: exhaustive tinydegrees3/4 cyclicinitialorders/support sizes1/2/
all4inputword choices, lambdas0..degree. Verify true hole gaps/count-position
identity and dual bounds. Two supplied83circle26input plants, one per framing,
same9shapes, seed255001. Save initial circle,S,all inputs/raw; directly verify
allholeorder/gap inequalities and all84assignment bounds at cap26. This is
supplied-key mechanics, not blind recovery. Same84selectionbudget for both
plants and target/control. No model/shift/alphabet variants after outcome.

Independent checker rebuilds maxprefixdifferences by scalar counts (producer
uses cached prefix-count arrays), validates all exact dual certificates/matrices,
physically replays supplied plants, and checks all input/key/code/plan hashes.
Source-only PDF/code bytes are not authenticated historical creator code.
