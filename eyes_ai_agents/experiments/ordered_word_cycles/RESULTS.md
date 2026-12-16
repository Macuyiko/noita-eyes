# N690: arbitrary ordered-pair action has no cycle-word obstruction

The actual four-map word search exhausts after116 retained noninitial states,
with maximum shortest depth4. Every retained partial permutation can be
completed to the cycle type of a nine-card action on72 ordered distinct pairs.
There is no exclusion, shared chart, recovered key or plaintext.

This is broader than N689's excluded affine-packed chart. The label-to-pair
chart is arbitrary here, with81 ordered pairs plus2 separate auxiliaries.
The same card permutation acts on both coordinates. Diagonal pairs form an
invariant9-label class; distinct pairs form a72-label class. Under the four
selected equal-input hypotheses, the connected68-label component must lie
entirely in the latter. These hypotheses are not established plaintext facts.
No specific pivot update or numeric encoding is used in this test.

The four maps are recomputed from the full1036-symbol data/corpus.json:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
All coordinates are zero-based, header-inclusive and half-open. No input was
silently truncated or replaced. All data were previously exposed.

## What was checked

All30 partitions of9 give an exact inventory of induced72-point cycle types.
For every tested word in the four partial maps and inverses, closed observed
cycles consume host cycles of the same length. Remaining open paths must fit
inside remaining cycle capacities. This is an exact cycle-type completion
test, not a common coordinate embedding. Different words may use incompatible
completions; survival therefore proves no joint compatibility.

Search retains domains of at least5 labels and skips immediate inverse letters.
All38 abstract signatures with at most4 observed edges admit some inventory
type, so smaller domains cannot yield an omitted cycle obstruction. The actual
search stops by finite state exhaustion, not its depth8,50000-state or30-second
limits. Independent audit checks that every allowed outgoing transition from
every actual state is already represented. Longer words under the same
minimum-domain rule therefore cannot improve this test.

Each direct map individually admits22,22,10,4 card cycle types, respectively.
For the stutter map the four possible card cycle structures are:

- six fixed cards and one3-cycle (order3);
- five fixed cards and one4-cycle (order4);
- four fixed cards, one2-cycle and one3-cycle (order6);
- four fixed cards and one5-cycle (order5).

These are conditional restrictions, not discovered state moves. An involutory
relative action cannot explain this stutter under the same assumptions.

## Calibration and audit

All16 fresh random conjugate nine-card controls survive the identical search:
15 exhaust and one reaches depth8 without an obstruction; no UNKNOWN. They
produce1906 retained states total. A full transposition of two pair labels
fixing70 others is rejected. Exhaustive six-symbol permutations (720 cases)
check the tiny three-card inventory/completion test. Generation, controls and
actual run take0.029seconds; no CP-SAT or substantial search was needed.

The independent auditor imports no producer. It reconstructs the inventory
using gcd/lcm cycle formulas, raw maps and68-component connectivity, regenerates
every control from the frozen RNG stream, explicitly replays every stored word,
checks completion with separate component traversal/packing, and verifies
finite closure (or the stated control depth bound). Audit PASS.

Result SHA-256: `5d4c3d14b1f4f03895a2958eb037cc5c8226f4145327ec9bd542de74bfc7b557`.
Auditor SHA-256: `7b01e1f3eff8005aeb808196151576ac9f93764956b1b4f25782dffd25bcbaa1`.
Exact corpus, plan and producer hashes are in result.json; audit.json binds
the result and auditor. Run run.py followed by audit.py using Python -B.

The next useful constraint would have to couple card identities across maps
or use a concrete full-history construction. Neither increasing this word
depth after exhaustion nor treating per-word completions as a chart is justified.
