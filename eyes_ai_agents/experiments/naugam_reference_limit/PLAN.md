# Frozen search for failure of indefinite reference legality

Question: after distinct-nonce panels with a common root read a common
body prefix avoiding BOTH nonce labels, must the root-rotated no-nonce
reference always read it too? N901 proves only protected prefixes, and
depth4 finite checks supplied no distinct-nonce counterexample. A concrete
legal pair whose reference read exits [0,K) falsifies the stronger claim.
No plaintext equality premise. Emit, swap(h,h+D), rotate RIGHT S.

Two separate deterministic stages, each stop on its first counterexample:
1. n5/K2, n7/K3, n9/K4, all D/S satisfying K<=(D+S)%n<=n-K,
all distinct nonce-head pairs, identity root (arbitrary labels are gauge).
Breadth-first legal common-prefix paths to depth16, at most5000 joint
states/configuration,300000 edge expansions/30s overall. Report any caps,
do not call capped/depth-bounded survival a proof.
2. Exact83D33RIGHTS8K41, identity root, lexicographic distinct head pairs.
Beam64/depth40, at most300000 edge expansions/30s overall. Branch on ALL
shared readable cards except the two nonce labels. Retain highest priority
states: more encountered passive partners, then more reference-illegal
common next cards, then lexicographic prefix. Check every expanded edge
for reference failure before beam selection. No retry/tuning/new seeds.

Controls: preserve N901's protected-prefix implication at every expanded
edge; positive source899000 five-cell reference replay; known unguarded
single-panel negative n5D2S1K2/nonce4/body1 must be found by independent
replay. Audit found witnesses using separate stationary card-position
updates, including all header/body input caps, exact ciphertext identity,
nonce exclusion and earliest reference failure. No SAT/target key fitting
or key-recovery claim. Any83example is synthetic, not target plaintext.

Load and hash full data/corpus.json1036; source and relevant prior result
hashes. All target data already exposed. Coordinates raw0based/header-
inclusive/half-open, with body indices separately named where used. No
statistical significance from found examples; no mechanism exclusion.
If refuted, stop the unguarded-long-reference direction, not the cipher.
