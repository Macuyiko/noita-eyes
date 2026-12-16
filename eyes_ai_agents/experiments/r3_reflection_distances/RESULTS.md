# Shared pair distances for a reflection-trigger deck

Specialize N1092 to u=-1. Read an input slot in [0,K) from a
shared arbitrary 83-card starting deck. After a nonzero
read, new slot j takes old slot j+s. After reading slot
zero, new j takes old v-j. Both operations preserve the
unsigned cyclic distance between any two cards.

All 1,036 ciphertext cells are loaded from data/corpus.json.
Use either all cells or the 1,027 body cells when raw 0 is
external. Positions are zero-based, header-inclusive and
half-open. All data were exposed. No plaintext equality or
assumption about the meaning of slot zero enters the test.

## Joint windows and a common chart

Take all adjacent pairs and all windows of lengths three
through eight where the first label recurs. That gives
1,259 external windows and 1,268 ordinary windows, with 29
different equality patterns in each frame. These windows may
overlap. Use each pattern's result at every location where
it occurs. This is deterministic constraint propagation.

For each window, enumerate every joint trigger schedule.
Follow the exact position function from its first deck to
each later deck. Each observed emission restricts the
possible starting positions of that label. A perfect matching
in these domains decides whether the schedule can produce
the window from an arbitrary deck. Across feasible schedules,
collect possible unsigned distances for every label pair,
using products of the two domains. Those products may retain
values that a complete matching cannot realize, so they give
an outer bound. Intersect the resulting distance sets across
all occurrences of a given pair.

If all pairs retain a distance, fix the two labels with the
fewest possible distances as chart anchors. Translate the
first to slot zero and reflect the chart if needed to put
the second on its positive side. Try every remaining anchor
separation. Propagate distances through the chart and enforce
distinctness of all confirmed slots. Reject if all branches
contradict. A surviving branch can still fail chart completion
or have no shared physical trigger history.

## Coverage and results

The budget was every N1092 reflection survivor at its maximum
legal width and every width-37 reflection survivor, in both
framings. A maximum-width rejection covers all narrower
windows at the same offsets. The wider R3 multiplier family
is outside the reflection invariant.

| Window and framing | Entering test | Local schedule failure | Conflicting distances | Chart propagation failure | Unresolved |
|---|---:|---:|---:|---:|---:|
| Maximum, external | 5,778 | 256 | 2,367 | 40 | 3,115 |
| Maximum, ordinary | 4,727 | 199 | 1,388 | 38 | 3,102 |
| 37, external | 476 | 3 | 8 | 0 | 465 |
| 37, ordinary | 476 | 3 | 8 | 0 | 465 |

The lowest surviving maxima are 5 external and 9 ordinary.
The full scan confirms that opposite-frame root tests can
leave different settings. At width 37 even the shared
distances rule out few candidates. No decryption or full
working key was acquired.

Four full-length controls retain their planted reflection
settings and were independently replayed. The scalar audit
enumerates schedules by moving all 83 slots and rechecks all
width-37 exclusions plus stratified cases elsewhere. It
checks complete parameter coverage against the compressed
N1092 outputs. The result and audit pin code, corpus and
prior outputs. No corpus cells were reserved as unseen.
