# Fresh-output collision invariant:131 conditional input inequalities

N876 gives a new logical constraint for head-selected swaps followed by a
shared shuffle. It permits passive movement of unseen cards; it is not the
N455 emitted-only origin rule or N469's fixed-hub/no-double argument.

Model: common initial permutation of unique labels; emit at h, swap h with
fixed f(h), apply one shared fixed position permutation P. Naugam's offset
swap/right rotation is a special case. No universal no-double axiom, alphabet
cap, contiguous window, or repeated-plaintext premise is used. Full-domain
nonce first inputs qualify if they emit and perform this same update from
the common root. Free per-panel resets, input-dependent post-shuffles and
general GAK/XGAK updates are outside the theorem.

Until either panel reuses a label from their COMBINED prior output history,
different fresh outputs require DIFFERENT input positions. The invariant:
where the two decks disagree, at least one card has already been emitted.
Fresh emissions preserve this invariant under a head-selected swap and
shared shuffle. A common fresh output does not imply equal heads. The short
proof, including self-swaps and overlapping partners, is in THEOREM.md.

Full sole-corpus extraction across36 aligned panel pairs gives131 inequalities,
36 at raw0 and95 later. Guaranteed-prefix frontiers range from raw6 to12.
In particular, at EACH raw position3,4,5, all E1/W1/E2 heads differ from ALL
W2/E3/W3/E4/W4/E5 heads (54 inequalities). This remains true even if N875's
raw2 outlier exists. These are MODEL-CONDITIONAL position inequalities, not
named letters, recovered keys or assumed isomorph plaintext identities.

Every constraint carries its exact raw coordinates, observed prefix and
first-reuse frontier. All1036 cells are loaded/hash checked; the logical
analysis deliberately concerns only these explicit fresh prefixes. No
unproved continuation after the frontier is treated as a constraint, and no
benchmark fixture replaces the corpus. Overlapping pairs are not independent
replications. Sixteen global bijective label renames preserve all coordinates
and frontiers; these are invariance checks, not statistical nulls/p-values.

Local validation exhausts n3/n4 relative deck permutations, ALL compatible
seen sets, fresh head pairs, ALL partner functions and ALL shared post-
permutations:255 valid seen states,655 head pairs,153253 swap transitions,
3647454 post-permutation checks. Deck A is renamed by CARD LABELS to identity;
positions and the partner function are not normalized. Independent audit uses
scalar card-position collisions and counts free map entries/post-permutations
by symmetry. General83 validity rests on the proof, not exhaustive83-card search.

The boundary matters. n9,D8,S2,R={0,2,6}, common identity root:

```text
inputs:  6,0,0,2       2,0,2,2
outputs: 6,7,6,4       2,7,6,5
```

At raw2,6 is reused; at raw3 NEW labels4/5 use the SAME head2. This retains
the fixed recipe/common reset/universal no-doubles and has no observed CT
doubles. It refutes blindly applying the inequality to fresh-looking outputs
AFTER a reuse. Prior exposure to a label in EITHER panel is decisive.

No native key fitting, plaintext equality assumption, candidate selection,
language, blind historical prediction, mechanism identification or solution.
No contradiction with the Eyes or compatible full key is claimed. Exact code/
input/control/result hashes in result/audit JSON. Raw0-based/header-inclusive/
half-open. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/fresh_output_invariant/check.py
```
