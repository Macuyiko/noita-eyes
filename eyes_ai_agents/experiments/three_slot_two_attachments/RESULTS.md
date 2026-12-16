# Every two-attachment three-slot recipe fails on W3

All ten two-attachment trees are excluded on W3's full
121-cell body, raw [3:124). Every exclusion has an
independently checked SAT proof. Combined with N974
and N975, a transitive three-slot XGAK recipe with
unique readout in both directions and universal no
doubles needs **at least three nonroot attachments**.

An attachment is nonroot when the child input uses
the head or tail of another input as its third slot,
instead of using the common spare slot. With two
nonroot edges, the graph is a chain, has two children
sharing one parent, or has two disjoint edges.
The two head/tail choices are ordered on a chain.
The other two shapes have interchangeable edges.
This yields all ten cases.

| Shape | Orientations excluded | Proof method |
| --- | --- | --- |
| Chain | HH, HT, TH, TT | Standalone routing |
| Shared parent | HH, HT, TT | Standalone routing |
| Disjoint | TT | Standalone routing |
| Disjoint | HH, HT | Bidirectional routing |

H and T indicate attachment to a parent head or tail.
All final proof formulas omit the bound on the number
of generic inputs. These exclusions therefore need
neither a generic input count nor any proposed input
ties or shared panel reset. The three observed W3
lag-two returns constrain the inputs by the physical
N974 rule. No assignment of those returns to the two
attachments is assumed.

The ten blind controls all reconstructed complete
121-cell physical witnesses. CP-SAT with 16 workers
then reported infeasibility for nine Eyes cases and
UNKNOWN for disjoint HT at its 20-second limit.
Coupling the two time directions recovered the
additional planted control and found disjoint HT
infeasible in 3.12 solver seconds. The independent
Boolean proof checked in the same scope. Disjoint
HH reached the standalone proof budget; coupling
its forward and reverse orientations supplied the
checked proof. Earlier timeouts remain in the receipts.

Reversing a valid XGAK run interchanges every
input's head and tail, reverses its update, and
reflects each generic next-use arc in the body.
Disjoint HT is its own reverse after exchanging the
two components. Disjoint HH reverses to disjoint
TT. The audit directly checked those identities on
every physical slot and input.

The independent auditor enumerated the topology
catalogue by label permutation, verified 230 small
input/output pattern cases, replayed every blinded
control, regenerated each accepted CNF and checked
all ten proofs again. The proof launchers supplied
some nonzero terminal wrappers after writing
completed artifacts. Verification used the archived
proof bytes and independent checker outputs.

All 1,036 actual cells were loaded; the explicit
exclusion target was the W3 raw-3 body. Coordinates
are zero-based, header-inclusive, half-open. Exact
input, source, key, CNF and proof hashes are archived.
The model with three or more attachments remains
open. No historical key, plaintext or held-out
prediction was recovered.
