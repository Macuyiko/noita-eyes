# Reversibility consequence of N245's mandatory codes

This is a post-evaluation deduction from the previously exposed N245 result,
not a new language/parameter search or an original preregistered N245 outcome.
Same numeric rule c=((p XOR previous)+K)mod83, K0..82, fixed7bit input support S.
All supported input codes selectable at every reachable previous state. No
state-dependent support, hidden relabelling, clock or added state. Distinguish
fixed injective plaintext codes from optional fixed homophone aliases F(p).

N245forces at least99codes into S for every K using670body-internal prefix
pairs. A reversible injective-coded cipher has at most83inputs per state.
More concretely exhibit two mandatory codes colliding at an observed previous
state, with their two source forcing witnesses. Same output also gives the
same next state, so later outputs cannot repair this ambiguity.

Pure construction check before this target consequence: full128code collision
graph over previous0..82 has two64vertex components, labelled bit0 XOR bit6.
This calculation used no actual corpus. With aliases, colliding supported
codes must denote the SAME plaintext symbol. Question frozen now: for each
actual mandatory set B, is its induced collision graph connected within each
of these two classes, and does every optional code have a neighbor in B?
If BOTH hold, every possible S superset B has at most two plaintext classes.
If either fails, do not force the two-letter conclusion. Always retain the
injective-code impossibility separately. No bit/byte/text decoder search.

Budget: all83already specified K, exact finite graphs and certificates only.
Full1036sole corpus loaded, reconstruct SAME670prefix transitions as N245;
no reserve use for exclusion. Raw current positions[2:floor(2*n/3)), zero-based
header-inclusive/half-open; pair interval[i-1:i+1). All data exposed, no blind
split or significance. Null controls unnecessary for a cardinality/graph proof;
N245's pair-preserving control has the same mandatory sets as an invariance.

Mechanics positives: all64even input codes are injective at EVERY previous
state/offset, proving this rule can be reversible for other data. Their graph
has64isolated vertices. All128codes have exactly two connected classes;
their aliases really decode unambiguously by bit0 XOR bit6. These checks
precede applying the theorem to mandatory sets. No unknown-key recovery claim.
Independent checker directly tests pairs of codes across previous states,
vs producer grouping by emitted output; re-enumerates unique preimages and
source witnesses, induced component trees, optional-code attachments and one
concrete reachable-state collision per K. Record exact corpus/prior/plan/code
hashes. No key, language or binary framing extension after this result.
