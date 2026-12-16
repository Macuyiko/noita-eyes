# N718: concrete nine-card moving-hole cipher

Frozen2026-11-13 before evaluation. New construction, not a claim about Noita.
Positions are84unordered3subsets of9card identities. A board has83distinct
outputtiles+oneblank. Head is an ordered9card deck; blank position is its first
three identities as a set. Input chooses3positions P, stable-extracts those
cards to front, emits tile at the new head triple and swaps that tile withblank.
Exclude P=first3, so every emission is a genuine nonblank tile.

Inverse: from emitted tile's current board position and known head, its three
identity positions give unique P; stable extraction updates head. Given input,
undo the position permutation and blank swap. Equal input words from different
states have a fixed card-identity relabeling linking head decks, which induces
a fixed permutation of triple positions and therefore a ciphertext bijection.

Automatic no-doubles: after input P, the previous blank triple appears at the
positions r(P) occupied by the old first3cards in the newly extracted deck.
For stable extraction r(P) is one of only3subsets, according to intersection
size|P intersect first3|=0/1/2:345,034,013(zero-based). Remove those3inputs from
the83nonblank choices, leaving80commands. Then no two consecutive CTsymbols
can be equal for ANY input word/state. No alphabet26assumption or homophone
exception is introduced; there is no established letter map on80commands.

This is a concrete moving-hole mechanism left open by N643. The board changes;
relative CTmaps are not one static S9action preserving one fixed unavailable
triple. N322nearest-neighbour bipartite and N632/N717additive-colour quotient
premises are not assumed. Do not carry those exclusions over blindly.

Validate algebra and prototype with all80^2input pairs and arbitrary head
covariance; exhaustive small n5three-subset analogue for generic inverse and
same-word covariance, plus explicit n9statepairs/shortwords. Two fresh full
1036-shape common-reset sources718000/718001, all4hypothetical word groups,
80allowed inputs, no CTdoubles. Construct initialtileboard to preserve actual
9firstsymbols and common66/5opening using allowed forced prefix moves; expose
this profile conditioning. Source keys not recovered from ciphertext.

Record largest component of observed partial CTword bijections and diagnostic
N632F2equations. These are descriptive checks/countercontrols of old-premise
scope, not fitting or significance. Independent full forward/decode/inverse,
allword equalities/no-doubles/covariance and head-mask mechanics. Actual corpus
soledata/corpus.json loaded for shapes/profile/windows, unchanged, no actual
key fit or claimed plaintext. Raw0based/header-inclusive/half-open/all1036
including firstsymbols; head/board reset is a model hypothesis. Budget30sec
stdlib,no CP-SAT/unknown-key solver. Hash inputs/key/code, report/ledger/verify.
