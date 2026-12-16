# Distinct-head inverse-successor coupling rejects one frozen game-quote assignment

This is an additional exact necessity for a specified ordinary deck model,
not a Noita mechanism identification. A character a selects a fixed position
permutation P_a; update D<-D P_a then emit top. Assume distinct operation heads
h_a=P_a(0), enabling immediate character-by-character decoding given the state.
That extra assumption is NOT established for the Eyes and was not required by
N318's weaker word-trace compatibility screen. Initial decks remain arbitrary
and independent, and no input alphabet or language limit is imposed.

Before input pair ab, entry top is D(0); after both operations it is
D(P_a(P_b(0))). Equality occurs iff h_b=P_a^-1(0). Since heads h_b are distinct,
a fixed a can have at most one returning successor b. This is genuinely more
information than the rule that repeated copies of the SAME plaintext word
have isomorphic entry-inclusive ciphertext traces. It links DIFFERENT words
ab/ac via the common first operation. Multiple a may share the same b; the
successor relation need be neither injective nor symmetric. No independent-head,
state-dependent-operation or delayed/global decoding exclusion is implied.

The six FIRST N318 source assignments were frozen before this test; no text
was reselected, optimized or searched. Results:

| Profile | Actual frozen assignment | Control frozen assignment |
|---|---|---|
| letters | no obstruction | no obstruction |
| space | rejected under distinct heads | no obstruction |
| printable | no obstruction | rejected under distinct heads |

For the actual spaced assignment, W3source-input[94:96] is `wl` and E3[27:29]
is `w ` (w followed by space). Both return to the entry card: full raw traces
W3[94:97] and E3[27:30] each have equal first/last symbols. This would force
h_l=P_w^-1(0)=h_space, contradicting distinct heads for l and space. All raw
coordinates are zero-based/header-inclusive/half-open. These source strings
are frozen hypothesis quotations, not recovered plaintext observations.
The printable control has analogous a->b/a->l and n->e/n->u conflicts.

Thus one actual source assignment and one control assignment are excluded only
under the added distinct-head ordinary semantics. The other assignments remain
UNKNOWN at full-key level; passing does not supply a key. The complete game-book
source family is NOT excluded, because no remaining assignments were searched.
No source likelihood/p-value or historical intent follows from the case counts.

The negative fixture plaintext xabxac with ciphertext0,1,0,2,3,2 passes the old
same-word entry-pattern test but contains returning ab and ac, violating the
new rule. An explicit4point key with three distinct heads has all three first
operations returning to the SAME successor, confirming that no unjustified
successor injectivity or reciprocity is enforced. All2592complete3point
permutation-triple/initial-deck/input-pair cases satisfy the theorem; eight
full83point known37-input keys add10952physical checks. The N318 known shared
operation key with nine independent IVs also passes and matches every return flag.
These are mechanics/theorem fixtures, not blind key or language recovery.

An independent checker uses inverse card positions instead of producer deck
lists, re-derives source/input/full-raw coordinate conversions and every return
flag, verifies all same-first/different-successor and same-word consistency
certificates, checks the allowed/negative fixtures and known key algebra, and
binds all hashes. Sixteen global label renamings per case preserve the exact
result by equality; they are invariances, not statistical replications. Initial
script import failed before actual evaluation (workspace root absent from module
path); the preserved run.import_initial.py was fixed only by adding that path,
then the unchanged model/preflight/query ran. No target result or budget was
changed after evaluation.

Full1036sole data/corpus.json symbols loaded unchanged; h1bodies1027 explicitly
modeled, no cross-panel joins. All target/source assignments previously exposed;
no held-out prediction. Exact input/prior/helper/plan/code hashes and every event
are in result.json; known fixture key-array and checker/result hashes are in
check.json. Reproduce run.py then check.py with uv Python-Xutf8-B. No key,
plaintext, mechanism or solution is recovered. The useful outcome is an exact
head-coupling filter for future justified tests, not a bigger source search.
