# N177: pairwise pool bounds AFTER physical swap normalization

Frozen before computing new graphs. No language/letter fitting or unknown-key
heuristic recovery. N119/N120 concern raw pools; this experiment concerns pools
of INITIAL physical-slot labels behind the N173/N174/N175 swap models.

Models: (v) N173 header-selected pivot, common arbitrary C; per panel remove its
pivot label h from every pool; (iv_u) N174 fixed physical top/first IV swap, all83
possible common initial tops u; (s) N175 metadata/state fields and fixed top from
fullpos1. Active slot pools disjoint, static, arbitrary sizes/singletons, at most
30 classes, no language assumption. Choices either fixed cyclic order WITHIN
each panel, arbitrary order/initial phase permitted per panel, or independent
reshuffle on every completed pool round with arbitrary initial partial bag.
For (v), applying these rules to pool minus pivot is allowed; never create an
edge from a panel where either member is its unavailable pivot. These policies
are hypotheses, not observations about Noita. No extra swaps/rotations/skips,
pool changes or multiple letters per slot. General random homophony is outside.

Necessary conditions for two active labels in the SAME pool: cyclic projection
alternates; shuffle-bag projection can be partitioned into pairs of distinct
symbols with possibly a single initial symbol. A cyclic adjacent repeat gives
an incompatibility edge. For shuffle, adjacent repeats at BOTH index parities
within ONE panel disallow both possible offsets and give an edge. Do not combine
parity obstructions from separate panels (their phases are free). Pair projection
is necessary by deleting the other members from each full/initial partial round.

A31-clique of incompatible labels proves no partition into<=30 such pools for
THAT framing/initial top and prefix. An explicit31-clique in every one of83 iv
branches excludes that stated unknown-top model/policy. Failure to find31 is
UNKNOWN, not compatibility, chromatic upper bound or exclusion. A clique proves
a lower bound only; it does not recover plaintext or an exact minimum.

Sole data/corpus.json all1036 retained. Use original prefixes full[1:cut)679
for v/iv; full[2:cut)670 for s, cut=floor(2*n/3). State continuous; raw full
coordinates zero-based/header-inclusive/half-open. No suffix optimization or
second-prefix refit. All target data previously exposed. Physical-list decoder
must independently validate every candidate carrier array, including all83 iv
heads; arbitrary initial order must not be confused with an identified deck.

Budget: construct all pair graphs for85 target branches, both policies. For each
graph, at most83 deterministic greedy starts, stop at clique31. At each step
choose highest induced degree among candidates, ascending label tie. Start labels
ascending, best strict size/earliest tie; no expansion or exact chromatic search.
Record every found clique and explicit original-full-position pair witnesses.

Control: ONE common global label permutation, seed177101. It is an invariance
control, not a statistical negative or independent repetition. Apply SAME graph/
greedy budget to ALL85 transformed branches of this control. Head labels and
state fields transport under the permutation. Do not relax budgets or require
greedy-size equality (tie order can change); independently transport any actual
certificate as a separate invariance check.

Recovery/correctness check BEFORE actual: binary words through length10 compare
both pair recognizers with independent explicit cyclic/bag generators and phases;
fixed3-vertex clique negative, all tiny graph maximum-clique oracles through5
vertices confirm greedy output is a clique/lower bound (not exact optimum).
For each of3 framings and2 policies use16 known physical fixtures (96 total),
K=26/27/29/30, seeds177300+100*frame+20*policy+j. Balanced nonempty pools min2,
arbitrary common C, visible/hidden state by model, uniform random class sequence;
apply true per-panel pool-minus-pivot and random cycle/initial partial bag.
True coloring must have NOintra-pool graph edge, so no false31-clique. These
are known-key decision positives, not unknown-key recovery or English evidence.

Independent checker uses physical list slots and separate pair-block tests,
checks all graph edges and greedy budgets, every certificate endpoint/value,
known fixture RNG/key/plaintext-class hashes, all transported certificates and
3damaged artifacts. No imported producer/model engine. Bind code/input/key hashes;
ledger afterward; baseline verify. No HTTP, foreign/game execution or messages.
