# No period1..16 additive ordered-alphabet explanation of the three passage premises

**All16tested periods force q(0)=q(3), contradicting a bijective83-symbol
ordering q.** This is an exact exclusion of the model-plus-premises below,
not a plaintext result or an exclusion of repeating-key ciphers generally.

The model is

    q(c[n,t]) = s(p[n,t]) + k[t mod d] + b[n]  (mod83).

q is any shared bijection on83cipher values, k any shared period-d key,
b any panel-specific additive offset. s is a fixed input-to-residue map;
there is no language or input-alphabet cap. A given input cannot choose
different residues as homophones. Independent panel phase shifts, nonadditive
per-phase alphabets and variable schedules are outside the tested model.
Raw0 need not be plaintext or metadata: all equation cells are interior and
a common phase-origin shift can be absorbed into k.

The three full-cell equal-plaintext premises are H1 E2[39:71]~E2[74:106],
H2 E4[57:90]~E5[58:91], H3 E4[68:102]~W4[71:105]. Ciphertext repetition
patterns do NOT establish these plaintext identities. The entire L emitted
cells are hypothesized equal here, rather than the ordinary-deck entry+L-1
input convention. No H4 equality was included.

For each d1..16,99homogeneous equations eliminate the unknown repeated input
residues. Gaussian elimination supplies a weighted sum of original equations
whose only nonzero coefficients are +q(0)-q(3). A separate checker reconstructs
each source equation and directly sums the certificate modulo83, without
performing elimination. Thus no numeric/affine choice of initial alphabet,
different key letters or larger input alphabet repairs this specific conjunction.
The elimination ranks in result.json are diagnostic and are not independently
certified. The weighted contradictions do not depend on those rank claims.

This revisits N263's permissive per-phase substitution consistency result:
10,14,15,16pass that weaker necessary test under the primary premises. Here
the phase alphabets must all be translations in ONE shared ordering. Period14
therefore has no positive support from passing the earlier gate. N276's
uniform-slope ciphertext-feedback recurrence is a different model, not an
inherited exclusion used here. No new period range or language key was fitted.

Before actual evaluation, eight fresh full-nine-shape supplied-key plants use
periods2,7,14,16 and37/63input-residue supports. Position equality components
enforce exactly these three plaintext premises; all other cells are random.
No adjacency/coverage conditioning or resampling occurs. Each plant receives
all16period checks, and its true period retains UNKNOWN/no forced collision.
The independent checker physically decodes every cell of all eight full1036-
cell plants with the supplied q/key/offsets, confirms all passage identities,
and checks key/input hashes. This verifies soundness on known keys, not blind
key recovery. False-period control solver statuses are not independently
certified or used as a target significance comparison.

All1036cells of sole data/corpus.json were loaded;99source-alignment cells
per period enter equations, without a masked replacement corpus. Coordinates
are raw zero-based header-inclusive, half-open. All data/windows were exposed;
there is no unseen split, plaintext accuracy, statistical null or p-value.
UNKNOWN would not establish AllDifferent feasibility; no UNKNOWN actual
period occurs here. No cipher key, language or solution is claimed.

Corpus SHA-256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Result SHA-256:
54b162d7c8d4b061eaf332cb4edc260a62ebbf00acb77da9e35ddd4a8299694a.
All sixteen source-equation certificates and plan/code/control-key/input hashes
are in result.json; checker/result hashes are in check_receipt.json.

Stop this branch. A next cipher explanation must provide a different reason
for the local correspondences, or independently justify abandoning one of
these plaintext identities. The result is not a reason to extend periods
or fit a more flexible key to the same exposed alignments.
