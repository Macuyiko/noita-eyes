# A shared reference path without assuming equal plaintext

Model-conditional deduction, not an identified Eyes cipher. In the Naugam
emit/swap/right-rotate model, use the SAME initial root, rotated S, as a
reference deck that omits the nonce swap. The panel's deck is the reference
with two card labels interchanged: its nonce H and passive partner P.

Until either label is emitted, the requested card occupies the same position
in both decks. Thus both use the same legal head. Applying the same position
permutation preserves their two-label interchange. Induction proves equality
of the entire input prefix while it avoids H and P. This proof works for any
root, offsets, deck size and read-window size, including D=0 (identical decks).
It does not require independently guessing a shared plaintext.

For m DISTINCT nonce labels in one root, partners are distinct too. A common
prefix avoiding all these nonce labels and using fewer than m distinct cards
cannot have encountered all m partners. At least one panel therefore follows
the reference for that whole prefix. Repeated output cards consume no new
partner. After all panels encounter a touched label there is no claim here.

Consequently the six-panel Eyes opening [66,5,49,75,54] at raw [1:6) must
be legal on this common root-derived reference under this cipher hypothesis.
All nine force [66,5] at [1:3). The longer A3/B4/last3 common runs do not
automatically force reference legality for their entire lengths. Smaller
subgroups also inherit constraints already proved using larger groups.

Finite checks covered 6,488 configurations on n5/K2 and n7/K3, all D/S,
all 2/3-element initial-head subsets, identity and reverse roots, and ALL
legal shared output paths through depth four, including own-nonce outputs.
204,168 prefix cases passed, with independent card-position state updates.
The two roots are relabelings, not independent replications. No header-free
distinct-nonce counterexample to indefinite reference legality appeared in
this bounded check; absence is not a proof of that stronger statement.

A separate audit checks every five-card permutation, every two-label
interchange, every untouched read label and every D/S: 90,000 local induction
steps. A concrete unguarded-reference negative uses n5,D2,S1,K2, identity
root, nonce head4: body card1 is readable at head0 in the panel but head2
outside the reference window. The same counterexample works with duplicated
nonce rows, emphasizing the DISTINCT-label requirement. It is not a
counterexample for a group with two distinct nonce labels.

Existing full source899000 was replayed unchanged for all 1036 cells, then
its no-nonce reference independently emitted the six-panel opening using
heads [23,14,1,1,9]. The observed outlier panel may use different heads; no
common plaintext for all six is asserted. No synthetic key recovery or
actual key fit was attempted. No native solver was run. Full corpus loaded;
all target data previously exposed, no heldout forecast or statistical score.

The deduction justifies a potentially useful solver representation: a short
unconditional reference path, with further paths guarded by whether some
panel remains untouched. It does not establish a speed improvement. Keep
the old physical constraints, prove auxiliary extension/keyset equivalence,
and pass full planted recovery before evaluating a new target formula.

Run: uv.exe run --no-project python -B experiments/naugam_reference_lemma/run.py
then check.py. Exact corpus, source, key, words, ciphertext, code and plan
hashes are in result.json/audit.json. Coordinates are zero-based,
header-inclusive, half-open. Puzzle remains unsolved.
