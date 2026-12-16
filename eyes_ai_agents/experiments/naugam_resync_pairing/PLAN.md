# Factorized four-distinct-output reset encoding

Same exact joint compatibility instance as N833: p83/D33/rightS8/K41 common
arbitrary reset, external first symbol, E1/W1 raw[1:50), four mandated pureR4
blocks raw[25:29) and[33:37). Full1036 actual corpus remains the source.
No new plaintext hypotheses or parameter changes.

Replace each large four-head table plus four physical swaps with three exact
disjoint-neighbour-pair cases. For entry positions x(A),x(B),x(C),x(D):
AB/CD; AC/BD; AD/BC, each directed pair meaning x(Y)=x(X)+33 mod83.
Four different labels plus distinct root/state positions make each two edges
disjoint. Derive all four read heads from the entry positions and rotation
clock; require each head<41. Return exactly the entry deck rotated32.
This equivalence is limited to four pairwise-distinct output labels, which
all four blocks in N833's controls and actual data satisfy.

Preflight: compare the full allowed-head subset against all2241 previously
derived identity words and physically replay every declared geometric case.
Independent audit rebuilds the identity words by a different method and replays
all solver witnesses on full83-card states. No assumption of unchanged unknown
cards based only on projected card equality.

Reuse both exposed N833 source controls, same input bytes/topology and budgets
60s each; actual120s only if both yield physically verified witnesses.16workers,
external90/150s subprocess guards, no hints/seed/parameter/budget sweep. This is
an encoding substitution; not a fresh blind benchmark or isolated general speed
comparison. Failure or UNKNOWN is no exclusion. Actual SAT freezes the full
canonical key and tests unfitted raw[50:end) once without refitting. That is an
extension check, not plaintext-supplied prediction. No model found => no extension.
