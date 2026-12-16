# Self-referential opening guesses: no recovered text

The frozen combined BASE cribs were `thanks for playing noita` for E1/W1/E2,
`this ` for W2/W3, `this is an` for E3, and `this is a ` for E4/W4/E5.
EXTENSION replaced the last three with `this is a ciphertext`.
All start at raw position 1; raw 0 is unmodeled. These guesses were deliberately
selected after seeing the common-prefix lengths. They are not independent clues.

**Restored-order previous-output omission contradicts both combined sets.**
Under a fixed 83-card order and fixed rank-to-character table, removing only
the previous output changes a given card's rank by at most one, so it can have
at most two character readings. The BASE guesses require ciphertext symbol 2
to mean `n` at E1[20], `i` at E3[6], and space at E4[10]. No ordering or
homophonic rank table can satisfy all three. This does not reject each phrase
individually or the mechanism without these guesses.

**Pure MTF/MTB contradicts EXTENSION but not the checked BASE constraints.**
In MTF, the rank before a repeated card is the number of distinct other cards
since its previous occurrence. E1[22] and E4[19] both have known rank 15,
but the extension assigns them `i` and `x`. MTB complements the known ranks
to 82-rank, retaining the same contradiction.

BASE supplies just five known rank readings (MTF coordinates):
3=space, 8=l, 10=p, 13=o, 15=i. They imply 58 further character assignments
outside the supplied cribs, stored with exact raw positions in result.json.
These are conditional deductions from guesses on an already exposed target,
not independently verified letters. No adjacent assigned spaces occur; this
is merely descriptive, with no language rule or success criterion added.
No initial order was recovered and consistency of these necessary constraints
is not a complete-key witness. No word completion or new crib fitting followed.

The full sole corpus has 1036 cells, with all 1027 raw[1:n] cells used in
rank/forecast enumeration. Coordinates are zero-based, header-inclusive,
half-open for intervals. All target data were previously exposed. There is
no statistical significance, held-out plaintext accuracy, or language claim.

Before evaluation, two fresh full-nine-shape supplied-key fixtures encoded
the exact extension plus random suffixes, one per model, with 37 input
characters and homophones. The true full plaintext passes its own necessary
test. Independent check.py physically replays both transcripts, derives known
ranks by direct distinct-since-last sets, checks all actual contradiction
witnesses and all 58 conditional assignments, and checks input/code/key hashes.
These controls verify the predicates, not blind key recovery.

Corpus SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256: 2cf6dbba7963dd0ddd95a42fad6079041f884ec813017de603b5986763bfd0d3.
Exact crib, fixture key/plaintext, plan and runner hashes are in result.json;
checker/result hashes are in check_receipt.json.

The attractive full `this is a ciphertext` story fails these models. The
shorter MTF possibility remains unverified; it does not justify expanding a
phrase search or presenting supplied English as a partial solution.
