# The one-attachment three-slot recipe fails on W3

Both one-attachment variants of N974 are ruled out.
The earlier short windows could be fitted individually.
These longer literal intervals cannot be produced from
any starting deck under the corresponding recipe.

| Attachment | Verified infeasible W3 interval | Length | SAT clauses |
| --- | --- | ---: | ---: |
| Child attaches to parent head | [8:79) | 71 | 87,169 |
| Child attaches to parent tail | [26:79) | 53 | 50,266 |

Removing either endpoint of either interval admits a
complete physically replayed local fit. Thus each
reported interval is inclusion-minimal under contiguous
trimming. The independent UNSAT proofs omit the bound
of 39 generic inputs, so the conflict persists even
with unrestricted generic next-use chains. Neither
proof assumes any proposed cross-panel input tie, a
common reset, or a plaintext language.

Both proofs exclude every full W3 fit of the
corresponding recipe. A fit of the full panel would
restrict to a fit of the certified interval with an
unconstrained starting deck. Under the original N974
three-slot tree assumptions the Eyes therefore need
**at least two nonroot attachments**.

## Solving without invisible card labels

The child and parent are the only distinguished inputs.
All other inputs attach to the spare slot, and their
private slots are touched only by their own input.
Represent each generic input by its increasing chain
of event positions. Each generic event chooses its next
use or the terminal sentinel. A finite successor can
have only one predecessor. These constraints partition
the generic events into disjoint chains, each of which
is exactly one input.

A generic emitted card sits in its own tail until that
chain's next use. It then moves to the spare slot.
A backward recurrence gives the first emission time of
the card in the spare slot or one of the four special
slots. A generic use moves the spare card to its head,
and that card emits on the subsequent use. For a special
use, its literal inverse-slot map gives the corresponding
recurrence. This determines the next emitted occurrence of
each card, including whether it ever occurs again.

Demanding that every predicted next occurrence match the
ciphertext determines the complete equality relation.
Any matching chain assignment recovers a physical word.
The distinct card labels in its trace then assign the
visible portion of the initial deck bijectively. Unobserved
cards can be assigned to the remaining slots.

## Recovery and proof checks

Both unpinned 16-worker controls gave complete W3-shaped
replays with their planted return locations. Their input
equality patterns differ from the generating words even
after renaming, so this establishes witness recovery,
with unique plaintext recovery unproven. CP-SAT entered
active search on both positive controls. On the full
Eyes body it found infeasibility after 289 reported head
branches and during presolve for the tail branch.

The independent Boolean encoding uses one-hot first
emission times instead of the integer CP-SAT recurrence.
Glucose proofs were verified with DRAT-trim. An audit
rebuilt each full CNF, verified each proof again, and
replayed both trim witnesses and every positive. The
independent encoding matched 150 exhaustive small
pattern tests, and the routing recurrence agreed with
direct physical simulation on all 43,818 preflight
words. The proof launcher returned a nonzero status
after writing its results; the audit independently
verified the completed artifacts.

All 1,036 corpus cells were loaded. The primary target
was the full W3 body from raw index 3. The selected
intervals were derived afterward and every omitted
endpoint is recorded. Coordinates are zero-based,
header-inclusive and half-open. Inputs, logs, keys,
formulas and proof hashes are archived. No historical
key, plaintext, or held-out prediction was recovered.
