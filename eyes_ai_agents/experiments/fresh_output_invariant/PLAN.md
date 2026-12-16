# N876: fresh-output collision invariant and certified input inequalities

Frozen2026-11-16 before finite checks/extraction. Read N874/N875 and inventory
N455/N469/N845. Those unseen-card results concern other movement restrictions
or fixed policies; this proposed invariant ALLOWS passive unseen-card movement
and assumes NO plaintext-word equalities. No exact scoped ledger match found.

Model: unique-card common initial deck. A chosen position h emits deck[h],
swaps h with f(h), then applies one fixed position permutation P. The same
partner function f and P operate in all panels. Naugam has f(h)=h+D and P
a right rotation S. Read alphabet can be any size/set; the argument needs
neither universal no-doubles nor a contiguous window. A full-domain nonce
first input is permitted IF it emits and uses this same update from the same
root. Arbitrary different initial decks, input-dependent post-shuffles, and
general GAK/XGAK permutations are NOT included.

Proposed invariant for two decks A,B: at any position where they have
different card labels, at least one label is in T (the union of already
emitted labels from BOTH panels). Initially T empty and decks identical.
If BOTH next labels are fresh (outside T), after emitting, marking them and
updating both decks the invariant is preserved. Fresh different labels
therefore imply different chosen heads BEFORE that update. Equal fresh labels
may use different heads. At the first reused output, stop the inference;
do not silently extend it to later new-looking labels.

Local validation30s guard: card-label rename deck A to identity; exhaust n3
and n4 deck B permutations, ALL seen subsets satisfying the invariant, ALL
fresh head pairs, ALL n^n partner functions and ALL n! shared post-permutations.
Independent checker uses card-position collisions and counts unspecified
partner-map entries/post-permutations by symmetry. General83 validity rests
on a direct proof, not n83 enumeration or sampling roots.

Negative boundary control (same common root, universal no-doubles and no CT
doubles): n9,D8,S2,R={0,2,6}, identity root; words[6,0,0,2] and[2,0,2,2]
are expected to give CT[6,7,6,4] and[2,7,6,5]. At raw2 label6 is REUSED;
at raw3 both new labels4/5 use the SAME head2. This must refute extending
the fresh-prefix inequality past the first reuse. No seed/fixture search.

Actual full1036 sole corpus: for each of36 panel pairs in raw aligned time,
start before raw0 with empty seen set. For each position where BOTH labels
are fresh, record a head inequality if they differ and update the seen union.
At the first previously seen label in either panel, stop this pair's bound
and record the exact frontier/reason. This is an EXPLICIT prefix-only logical
certificate, not a truncated substitute corpus or claimed full entailment
closure. No fit, key search, assumed equal PT, p-value or language inference.

Sixteen deterministic global bijective label-renaming checks must preserve
all inequality coordinates/frontiers. These are invariance controls, not
independent replications or statistical nulls. No native large solver here.
Raw0-based/header-inclusive/half-open; all actual data preexposed. Exact
input/code/control/result hashes; append ledger after independent audit.
Corpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
