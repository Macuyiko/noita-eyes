# A concrete 38-input local-update model fails its forced toggle-pair prediction

This pass deliberately permits a modestly larger alphabet:38 distinct inputs.
The explicit independent-head construction uses31 main3-cycles and7 updates
that each swap a main edge and a separate extra pair. Its generated point-orbit
sizes are69 and seven2s. Every update uses at most two transpositions. Heads are
independent of update effects; read occurs before updating. The common initial
labeling is arbitrary. See PLAN.md for the complete fixed rule and scope.

The supplied-key fixture covers all83 output values in115 emissions and decodes
uniquely. Its38heads are distinct; all1444 input-pair cases avoid adjacent output
equality in every state because each inverse-update head lies outside the head
set. Thus38 inputs,83 outputs and no doubles are genuinely compatible in a simple
local construction. This is a mechanics fixture, not meaningful plaintext or
an actual Noita key. No letter assignment or recovered state is supplied.

To connect it to the actual data, assume ONLY the three recorded primary windows
represent the same operation AND read-head words after histories in a common
conjugate state group. The correspondence graph has a68-label component, one
2-component{50,71}, and13singletons. Under this explicit69+7pairs action, the68
component must fit in the69 orbit; adding the separate2-component would require
70 positions. Hence{50,71} must be one extra pair. It has exactly one read head,
and only that input toggles it. Its filtered outputs therefore must alternate
within each panel. With common reset the first observed pair member must also
agree across panels. These are deductions from unestablished model/alignment
premises, not observations of plaintext identity or actual group structure.

The observed filtered trace violates alternation twice, under both h0 and h1.
One source-grounded certificate is E1[68]=71 and E1[75]=71 with no50or71 in
E1[69:75]. The first-emitted pair members also disagree across panels. All raw
coordinates are zero-based, header-inclusive; intervals half-open. Testing uses
whole panels, including previously exposed reserved cells, not a held-out forecast.

Consequently this precise38-input construction AND the three operation/head
alignment premises cannot jointly explain the Eyes. It does not exclude general
38-input, local-swap, independent-head, larger-alphabet or deck ciphers. Changing
which inputs toggle the pairs, the orbit sizes or their head allocation creates
a different model and is not a rescue of this evaluated one. Unlike N119, the
claim does not require all83 labels to belong to fixed cyclic letter pools or
impose a30-letter cap. Only one forced pair is queried; no pair-fitting occurred.

Independent checking recomputes the source components using DSU versus producer
DFS, and validates every filtered source coordinate and absence interval. It
replays the fixture with inverse positions versus producer deck lists and checks
all heads, update permutations, transposition costs, point orbits, unique decode,
83-value coverage and no-double necessity. A damaged pair fixture is detected.
Sixteen global renamings of the full1036-cell corpus transport exactly the same
violations; these are representation invariances, not statistical nulls or
independent evidence. Corpus/plan/code/fixture-key/result hashes are recorded.

No source language, input character set, actual plaintext, mechanism or key is
identified.38could accommodate letters/digits/space/newline, but that mapping is
not adopted. No optimization, additional source, pair, parameter or alphabet
variant was tried after evaluation. Full1036-cell sole corpus unchanged; h0all
ordinary, h1explicitfirstexternal. All actual data was previously inspected.

Reproduce run.py then check.py with uv Python -X utf8 -B. result.json contains
complete fixture and source receipts; check.json contains exact result/checker
hashes. This closes the particular toggle construction, not the larger alphabet.
