# Position/head-name gauge diagnostic for arbitrary charts

Post-evaluation source diagnostic after N650/N651 return no key. Source
650000 is exposed and known; this is not actual Eyes fitting or new blind
recovery. Its unknown input palette has32 pair heads+5 static auxiliaries.
Treat numeric input-head codes as local symbol names, not plaintext letters.

If a permutation sigma fixes pivot0 and satisfies sigma(i)<sigma(j) for
every allowed head i<j, then conjugating positions and card identities by
sigma preserves forward three-cycles on all allowed heads. Initial identity
remains identity. Transform every pair-valued eye by sigma; auxiliary chart
entries stay fixed. This gives the same ciphertext from input codes renamed
by one bijection on the allowed palette. Such keys are plaintext-pattern
equivalent, even though numeric chart/head arrays differ.

Count these permutations exactly as linear extensions of the allowed-head
DAG on positions1..12, by4096-subset DP. Enumerate every extension and
construct each full chart. Physically replay all1036 source cells, check
global injective input-code renaming,<=37 support and distinct chart hashes.
Budget all12! possible mappings via order-respecting DFS, at most1000000
extensions; cap means incomplete, not a claimed exact key count. No solver
or selection/fitting occurs. Count only this gauge orbit, not all compatible
keys. Independent audit uses a separate remaining-vertex recursion and
inverse-position decoding plus tiny exhaustive permutation/subset checks.

Question: does this alone exceed N650/N651's128 raw-chart key cap? If yes,
their complete-enumeration recovery gate is unattainable on this source
even if all key inference succeeds. This does not explain the absence of
any returned key and must not rewrite the native UNKNOWN outcomes.

Potential next inference is symmetry reduction and recovery up to global
input-symbol renaming, with a new prospective gate. Do not retrofit such
a metric to call the earlier searches successful. Model/palette/source/key/
code hashes and coordinate conventions saved. All actual1036 target cells
previously exposed and not fitted. Raw zero-based/header-inclusive/half-open.
