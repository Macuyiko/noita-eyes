# Exact reflection-trigger recovery with an eye-sorted deck

Take the 83 documented eye symbols in their canonical
three-digit base-five representation. Sort them by any
priority order for the three coordinates, with independent
orders of the occupied digit values on each coordinate.
Allow every cyclic cut of the sorted deck as the shared
initial state. The leading canonical digit only takes values
0 through 3, so the search has 6 times 24 times 120 squared,
or 2,073,600 uncut deck specifications. Some specifications
become equivalent after a cut.

Apply the N1093 trigger rule. Read from a fixed contiguous
window [0,K). After a nonzero read, the new card in slot j
comes from j+s. After a zero read, it comes from v-j. Both
formulas are modulo 83. The search covers every s,v from
1 through 82 and every cut. At each setting test the largest
universally no-double window, min(s,84-s,v). Smaller windows
cannot legalize a failing read. The degenerate zero-stride
case has at most one readable slot and cannot generate
different panels from the common reset. A zero reflection
offset violates the universal no-double condition.

## Exact search and controls

For each uncut order and stride, start with all 83 deck cuts
live. Before any panel's first trigger, the deck undergoes
only the common normal rotation, so every next ciphertext
symbol directly restricts the cuts to a cyclic interval.
For every cut reaching a first trigger, test every reflection
offset consistent with the first post-trigger read, and
deterministically replay all selected panels. Check the
trigger-free cuts too. This partitions the search by first
trigger time and discards only cuts or offsets that already
fail an observed read. A reverse-orientation error in the
initial window mask was caught on the plant, corrected and
rechecked before target evaluation.

The first planted corpus uses the same nine panel lengths
and prefix topology as the external-header target. The
search recovers one physical key after fitting seven panels
with all 2,073,600 orders available. Five descriptions of
that key differ in how the cyclic cut is represented. All
decode the two withheld plant panels exactly, 232 body cells
in total. Three additional plants recover their exact
physical keys and the same 232 held-out cells with a search
over the four designated orders and every offset and cut.

## Target result

The sole analysis corpus is data/corpus.json, all 1,036
symbols. Raw 0 is either an encrypted cell or external,
leaving 1,027 body symbols. Both target framings have prior
exposure and there is no unseen target split. No plaintext
ties, language scores or assumed trigger positions are used.

| Framing | Uncut deck specifications | Cut and stride tuples reaching a first trigger at the optimistic width | Full keys |
|---|---:|---:|---:|
| External | 2,073,600 | 237,188,039 | 0 |
| Ordinary | 2,073,600 | 941,388 | 0 |

The logical coverage is 1,157,259,571,200 order, cut,
rotation and reflection tuples per framing. The interval
filter avoids replaying each of these separately. The
independent audit rechecks 16 chart and framing cases by
enumerating cuts directly and physically moving deck cards.
It independently replays every found planted key and
verifies the full search's five equivalent descriptions.
Inputs, outputs and sources are pinned. Coordinates are
zero-based, header-inclusive and half-open.

This excludes the eye-sorted starting order for the
specified reflection-trigger mechanism and shared reset.
General permutations, other triggers and read windows
without the structural no-double rule remain open.
