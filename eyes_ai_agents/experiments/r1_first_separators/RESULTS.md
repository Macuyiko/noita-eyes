# First separators in the stationary-deck R1 model

The nine panels cannot all start with a long word in this model.
With a raw-1 reset, at least one first word has **six or fewer**
ordinary symbols. With a raw-0 reset, the bound is **seven or fewer**.
At either bound, E3, E4, W4 and E5 must all have their first separator
at **raw 7**, at ciphertext label **60**. These are conditional
predictions for the specified mechanism and first-word length. Both
framings still admit histories with earlier separators.

| Reset framing | Four-label sets examined | Compatible sets | Distinct first-separator histories | Largest possible shortest first word |
|---|---:|---:|---:|---:|
| Raw 0 | 1,837,620 | 207,322 | 382 | 7 |
| Raw 1 | 1,837,620 | 217,137 | 196 | 6 |

The raw-0 extremal condition leaves 514 label sets. The raw-1
extremal condition leaves 604. Each framing uses all nine panels
and allows any panel to have no separator if its complete trace
permits it. Every Eyes history found here contains a separator
in every panel. No minimum word length was imposed during enumeration.

## How the first separator is constrained

The model is the stationary-ordinary N1211 R1 cipher. It has one
common reset deck, 29 two-slot ordinary pools, seven three-slot
ordinary pools and four separator slots. A separator read chooses
one of those four slots by position modulo four. Ordinary reads
leave the deck fixed.

The first separator is the earliest occurrence of any of the four
separator labels in that panel. Its position fixes the label's
phase in the separator pool. The same labels and phases have to
work across all nine panels.

The avoid-previous fallback never starts in the first word. The
previous label is absent initially. Afterwards, consecutive reads
within a pool select distinct phases, and different pools have
disjoint labels. Therefore an ordinary label read before the first
separator can occur only in one residue modulo two or modulo three
across all panels. A matching assigns labels to the five residue
bins with capacities 29, 29, 7, 7 and 7. These conditions characterize
the first-word traces with an arbitrary arrangement of the pool
labels and unrestricted plaintext. A surviving first history still
requires consistent updates and plaintext after the boundary.

## The second-separator check

Panels with first words of the same parity apply the same first
update and then share a deck. The second check tests each resulting
group. It allows a consecutive separator and relaxes the
ordinary phase during the longest possible avoid-previous
displacement at the start of the next word. All 332 raw-0 groups
and all 153 raw-1 groups have a compatible relaxed assignment.
The second check therefore eliminates none of the first histories.
It leaves the exact second words and joint updates open.

## Verification

Independent vectorized enumeration reproduces all five frozen
candidate tables, including the two plants and a complete global
relabeling. The physical decoder checks every planted cell, including
a panel with no separator. The capacity test agrees with 180 tiny
exhaustive assignment cases, and sampled surviving rows pass a
separate matching implementation. Independent checks replay all
532 saved parity-group witnesses across the Eyes and controls.
The first second-stage build hit a Numba type error in a phase
comparison. Direct comparisons fixed the error before that stage
produced a result.

All 1,036 target symbols were exposed. Coordinates are zero-based
and header-inclusive. Neither the first-word fit nor the relaxed
second-word fit supplies a historical key, language, or plaintext.
