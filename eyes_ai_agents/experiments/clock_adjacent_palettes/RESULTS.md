# Minimum period for a shared clock with no doubles by design

An input-independent shared clock needs at least **234 phases** to
explain the Eyes if it must prevent adjacent duplicate outputs for
every possible input sequence. This holds with private starting offsets
and in both treatments of the first symbol. With a common starting
phase it fails at every period. There is a reversible 37-input fit
at period 234 in each framing.

## Constraint and exact search

The clock advances by one per symbol. For each phase, the output palette
is the set of eyes it can emit over all input symbols. If a label belongs
to two neighboring palettes, selecting its two inputs in succession
emits a double. Thus the palettes must be disjoint across every
neighboring phase, including the last-to-first transition.

For two occurrences of the same label at times a and b, their phases
must never differ by one in either direction. Within one panel this
rules out periods dividing a−b±1. Across two panels it forbids certain
relative offsets for the whole pair. These pairwise constraints are
sufficient for observed-palette placement, since every possible conflict
is between two occurrences of the same label. The search fixes the
longest panel at phase zero and checks all remaining offset combinations
using those exact constraints. None reaches the 100,000-node cap.

The common-reset certificate is E1[7] = E3[8] = 29. These times have
neighboring phases at any period with a common reset, including when
raw 0 is omitted in both panels.

| Case | First fit, raw 0 retained | First fit, raw 0 external |
|---|---:|---:|
| Eyes | 234 | 234 |
| First directed-pair-preserving shuffle | 255 | 236 |
| Second directed-pair-preserving shuffle | 247 | 247 |

The Eyes use offsets 58, 116, 161, 205, 0, 42, 95, 177, 3 in canonical
panel order under both framings. These offsets require at most six
observed labels per phase. The shuffle comparisons preserve panel
openings, endpoints, and within-panel directed pair counts. They
indicate that a long required period also occurs in inputs with the
same pair counts and altered order. There are only two shuffles.

## Reversible completion and controls

For the two Eyes placements, a second solver partitions the labels
into banks of 41 and 42. Every phase keeps its forced labels and fills
its remaining slots from the bank for its parity, skipping labels
forced at neighboring phases. This gives two complete 234-row tables
with 37 output labels per row. Both CP-SAT calls entered active search
with 16 workers and found a valid completion within the 15-second
budget. The audit replays both forward and inverse on every symbol.

The two odd-period 37-input controls find their correct periods of
13 and 15 on the first seven panels and on the complete nine-panel
sets. Both even-period plants have two-phase placements in the
unrestricted-width test because their parity banks are disjoint.
These tests measure recovery of a feasible period only. The audit
also uses the original planted tables and offsets to replay the known
inputs and ciphertext in all four controls, including W4/E5.

The independent checker uses explicit offset sets, anchors a different
panel, and reproduces all 1,517 period decisions. It also checks 6,189
forward and inverse cells and the matched directed-pair counts. Source,
input, log and key hashes are recorded in the experiment receipts.
The target is the full previously examined corpus, with no guessed
plaintext equalities or language. Coordinates are zero-based and
header-inclusive.

The bound applies to fixed, input-independent cyclic state and a
universal no-doubles rule. Models in which inputs change the state,
or in which doubles are absent only for the chosen message, are outside
the bound. The 234-phase fits use freely fitted phase tables. Independently
renaming the input entries in each row preserves compatibility, leaving
the fitted code stream undetermined.
