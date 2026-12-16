# Correction after the first subset attempt

The first export left 3,403 nonliteral equality atoms in the H1
formula because its single large bit-vector Distinct was expanded
after bit blasting. Abstraction lost the link between those atoms
and the rank bits. All three single-policy SAT outputs failed
permutation extraction, and all three pair runs reached the wall
cap. Those files are kept as an invalid encoding attempt.

Expand all pairwise rank disequalities before bit blasting and
assert that every emitted atom is a Boolean constant with no
arguments. Use a fresh output directory and repeat the original
scopes and budgets on the corrected encoding. This is a formula
correction, with no extra solver time per valid case. The previous
N930 proof used explicit pairwise disequalities. Regeneration of
its pre-DIMACS clause AST found zero nonliteral atoms.
