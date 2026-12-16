# One three-slot recipe replays all nine Eyes panels

A fixed 83-slot, 41-input XGAK recipe replays every
one of the 1,009 body cells with one independently
chosen starting deck per panel. It has one
distinguished parent input and 40 leaves.

| Leaf attachment | Number |
| --- | ---: |
| Spare slot | 27 |
| Parent head | 9 |
| Parent tail | 4 |

The parent itself also attaches to the spare slot.
All input updates are three-cycles. They connect all
83 slots and have distinct forward and reverse
read heads. Those head sets are disjoint, ensuring
no adjacent doubles. Fixed permutations and fixed
read slots give the usual global perfect-isomorphism
property. Of the 41 possible inputs, the saved words
use 39 distinct input symbols across the panels.

The independently replayed [witness](witness.json)
contains one common ordered slot recipe, all nine
distinct-card starting decks, and all nine anonymous
input words. The first body cell is raw index 3.

## What remains unexplained

The saved words conflict with 72 of the 93 proposed
N933 equal-input ties even after allowing each panel
an arbitrary within-pool renaming. For example,
E2[41] and E2[76] use a tail-attached and a
head-attached input respectively. Renaming the
individual inputs cannot equate those roles. This
diagnostic concerns these particular fits; it
does not reject other input words under the recipe.

The shared-start E1/W3 test passed with pinned
inputs on its full planted pair. The blind planted
pair hit the time limit despite active search.
The actual shared-start solve was therefore unrun.
The full replays establish an exact compatibility
result for independent entry decks. They neither
establish a shared entry deck nor identify language
or historical plaintext.

## Construction and scope

The fixed three-attachment catalogue has 44 shapes,
counting head/tail orientation and identifying input
renamings. The 300-solver-second catalogue reached
18 shapes. Seventeen blind controls replayed and
one timed out. W3 gave three provisional
INFEASIBLE statuses and fourteen UNKNOWN. The
four shared-parent shapes were retested with the
bidirectional model and all four returned INFEASIBLE.
Those solver statuses have no independent UNSAT
proof here. The remaining 26 catalogue shapes
were unrun.

The key change was to treat every child attached
to one common slot as an anonymous leaf chain.
That leaves only three shared slots to track, the
spare slot and the parent's head and tail. The
first unrestricted W3 replay used 13 nonroot
leaves. The separate optimization found a full
W3 replay using nine, with exact minimum unresolved.
The all-panel test kept the original 13-child
recipe and fixed capacities before testing
any other panel.

The independent forward cross-panel recovery gate
timed out on its long synthetic control. The
bidirectional encoding recovered that same
control and replayed each of the remaining eight
Eyes panels. It couples the next-use chains to
their reflected reverse paths and exchanges the
head and tail pools. No input ties were imposed
on those replays.

The auditor independently regenerated the topology
catalogue from labeled edge sets, checked the
formula inputs and replayed every witness with
literal permutation arrays. Input, source, program
and key hashes are archived. All 1,036 raw cells
were loaded and the body convention was frozen.
Coordinates are zero-based, header-inclusive and
half-open. All corpus values were already exposed.
