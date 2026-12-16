# N828: complete short-word state-collision and joint-output-pattern library

Freeze before enumerating or querying target. New question after N827, not a
retry of full deck recovery: can two differing ciphertext stretches, starting
from an arbitrary COMMON deck, end with exactly the SAME full deck after2..4
steps? Equal visible suffixes alone do not establish this premise.

Exact Naugam p83,D33,S8,K41, emit-before-swap/full right rotation/common entry
deck. No PT equality, letter mapping, language or initial key order. Enumeration
uses identity-labelled initial cards as a gauge only: arbitrary initial decks
are exactly global bijective renamings of those card identities. Full update
permutations depend only on the input heads. Updates reversible.

Enumerate ALL K^L head words for L2,3,4 (1681,68921,2825761). Group by EXACT final
position permutation, never hash-only equality. For every ordered pair in a
group, record the canonical repetition pattern of the concatenated two output
words, under global label renaming. Store complete bitsets for any collision,
pure-global-rotation collisions and nonrotation collisions, plus first witnesses.
Any ciphertext pair with that joint pattern has a local entry-deck witness;
an absent pattern rules out exact state coalescence for that length, not the
cipher or a longer state difference. No prefix-reachability assumption is added
to local witnesses.

Producer: remove the known rotation clock, read at (i-t*S) mod p, swap that slot
with+D. Four swaps move at most8 slots, so16bytes of sorted nonidentity(slot,
initial-card) pairs, padded255, are an exact final-permutation signature. No
probabilistic digest grouping. Auditor: independently enumerate physical decks,
literally swap and rotate, group by full83-byte final arrays, independently
canonicalize joint patterns. Compare complete bitsets and group-size histograms.
Pure rotation in physical coordinates is R^(L*S), not identity.

Construction-only algebra to verify, not a target inference: T_(a+S) T_a=R^2
when both heads are in the read window. For fixed D33/S8/K41,33 digraphs [a,a+8]
(a0..32) therefore have one update. Two disjoint swaps can also commute,
giving [a,c+8] versus[c,a+8]. Complete L2 enumeration must verify rather than
assume these exhaust collisions. Do not apply a uniform-word probability model
to unknown natural plaintext or infer intentional resynchronization.

Preflight tiny fixed parameter cases(5,1,1,2),(7,2,1,3),(11,3,1,4), L2..4:
complete head-word/pair enumeration by independent Python literal decks versus
both C libraries. Check all retained witnesses physically, including jointly
renamed outputs under fixed random decks; these are compatibility constructions,
not unknown-key recovery controls. Exact pattern coding checked by independent
restricted-growth enumeration. Negative patterns are those absent from COMPLETE
tiny libraries; no heuristic timeout becomes absence.

Budget:120-second cooperative deadline PER native enumeration, first producer
then independent auditor; no seed/parameter/configuration search or restart.
Store words/classes/group sizes/ordered pair counts/pattern counts/runtime/hashes.
If either incomplete or libraries disagree, no target queries/exclusions.
Sequential native classification is an exact finite enumeration, not a full
83-card key solver or CP-SAT worker preference issue. No full-key SAT attempt.

Target queries frozen: all36 panel pairs, first mismatch after their common
ciphertext prefix, lengths2,3,4, both raw0 included/external framings. Compute
following literal rejoin length as description only, never proof of full state
equality or a selection metric. Query complete libraries, construct/replay local
entry-deck witnesses for supported patterns. All216queries retained. No word,
window or length retuning. Source data/first splits were previously exposed.

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open, payload raw-external. No forecast,
p-value, language, whole-key/witness-as-solution or family exclusion. Append
ledger, pin exact source/key/model/code/library/input hashes, verify baseline.
