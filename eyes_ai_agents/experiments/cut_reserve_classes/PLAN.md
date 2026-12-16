# Shared reversal classes across separate passages

Use the ten nonreflected K=8..10 settings unresolved by N558.
Take every distinct 18-eye body pattern with at least four repeated
positions, first raw occurrence only. A passage may start with its
own arbitrary deck, but the cut and slot classes are shared across
all patterns. Enumerate all possible binary classes and all shared
reversal words. Intersect compatible classes after each motif. A
zero intersection excludes a setting even without continuous decks.

Use one exhaustive traversal per pair and pattern, at most 2^18-1
tree nodes, with early exit when all incoming classes have witnesses.
Replay every newly admitted class witness. Use literal known-class
plants and a no-double negative before the target, plus a global
rename invariance check. All data is exposed and no guessed plaintext
equalities are used. Freeze surviving class domains for future tests.
