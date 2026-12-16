# N884: direct lazy-root backtracking with exact decoded prefixes

Frozen2026-11-17 before implementation/search. Original fixed-front Naugam
emit deck[h], swap h,h+D, rotate rightS, common arbitrary root before raw0,
all ordinary inputs, no gauge/wordties/cribs/language/hints. Unlike N671's
projected CP master and N503's guided whole-key score, use direct finite DFS.
Each label's root origin is assigned at most once. Assigned next ciphertext
labels force their actual heads and exact swaps. Unknown frontier labels
branch over unused root origins. Dynamic ordering uses minimum candidate
count, tie by label. Root-domain intersections across currently stalled panels
and an exact matching of distinct frontier labels provide necessary pruning.

Precompute exact one-marked-card suffix viability, forgetting other identities.
At every node assigned labels must pass it in all current panel states;
an unknown frontier label's possible origin must pass every panel's suffix.
These are necessary relaxations only; every final key is physically replayed.
No card assignment is taken from source truth, fitted word or crib.

Native independent search partitions the first branching domain by index mod16,
16 concurrent ctypes calls with separate contexts, shared atomic stop only on
first complete physical key. No native SAT/CP. Unvisited work after witness is
STOPPED, not an exclusion. Exhaustion without a witness alone is UNSAT; node
or time caps are UNKNOWN. Same deterministic ordering/caps for each source.

Preflight: complete n5/n7 fixture root sets from N883 (16200physicalpermutations)
must match exhaustive DFS with suffix pruning ON and OFF. Compare an independent
Python chronological physical-deck enumerator on n3/n4 hand fixtures. Validate
every saved native suffix table against independently enumerated literal heads.
Check16-way partition disjointness/union on a tiny complete-root run, including
unused-root completions; first-read nonzero remains legal.

Sources already exposed. Before search independently replay entire source
traces/known keys. Small848000 p29D12S2K14:261train87reserve. One first-model
gate requires exact root/alltraininputs/all87reserve.16jobs each30s/max1million
nodes,60swholeworker outerguard. If fails, no83/actual fit. If passes, same
exposed827000 originalroot/words reencrypted p83D34S7K41/full1036,16jobs each
120s/max5million nodes/180souter. Full strict key/allinputs, no reserve.
No seed/ordering sweep or retries. Actual solecorpus full1036 loaded/hashchecked,
not fitted in this calibration. Complete known key is semantic control only,
never a solver hint. Record code/input/key/binary hashes/node counts/outcomes
and independent audit. Finite tiny checks guard semantics, not full recovery.
