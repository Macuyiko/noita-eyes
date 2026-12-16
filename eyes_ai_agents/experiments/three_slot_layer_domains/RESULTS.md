# A 48-symbol common-deck replay

One deck now reads the first 48 body symbols of E1, W1 and E2 under the
fixed N1005 chart. It starts before raw 1 and reads raw [1:49) in each
panel, for 144 fitted cells. The frozen deck stops at raw 50, 49 and 50.
The same 24-operation opening is shared by construction. No H1 or other
later plaintext equalities were imposed.

The previous N1201 guided search capped at 48 using constraints only where
the common opening splits. This run adds card-position domains throughout
the shared opening and each branch. Each update keeps an operation only if
every card can independently make a permitted transition under it. The
observed card must be at the read slot and no other card can share that
slot. Singleton slots are also reserved for their assigned card.

The relaxation removed 51,803 of 1,860,030 card-slot possibilities for the
Eyes, and 38,750 on the planted control. It retained all 11,029 operation
choices, counted across all distinct edges of the observed prefix tree.
The retained choices can still be mutually inconsistent. The exact model
also enforces the physical joint moves and the N1201 cut pair tables.

The 48-cell control fit in 2.7 seconds. The target fit in 27.1 seconds, with
search starting at 1.97 seconds and 911,940 branches in the solver summary.
All substantial runs used 16 workers. The two datasets have the same
branching and lengths. The tested bodies contain 317 symbols. They were
fully exposed and all inform the relaxed constraints, including positions
beyond the exact fitting horizon.

The relaxation preserved every physical position of the planted run and
every valid deck across 20 finite cases of 120 decks each. Fifteen cases
had at least one physical replay. The independent audit re-encodes the
reported words and checks the first failures against the complete bodies.
It also checks the hashes and the start and terminal entries of each
solver log. All coordinates are zero-based and header-inclusive.

## At 56 symbols per panel

The ungauged control fits in 43.2 seconds. The Eyes run starts search at
2.54 seconds and caps after 90.9 seconds. This leaves compatibility open.

The chart has two families of interchangeable leaf operations, with two
and seven members. Permuting the head and tail slots of those operations
preserves every read and update up to one common renaming of the operation
codes. There are 10,080 such arrangements for a fully labeled deck. The
additional solver orders the card labels at those leaf heads once, at the
common split. The check verifies every elementary swap against the whole
chart. The first symmetry-constrained control used a 56-symbol hint and
solved in 4.2 seconds. Its hint already fits the tested depth, so that time
measures a replay check. The separate control with the 48-symbol hint
solved in 27.7 seconds. That is one matched comparison against the
43.2-second ungauged run. The symmetry-constrained Eyes search started
at 3.11 seconds and capped at 120.8 seconds after reporting 2,861,402
branches and 464,226 conflicts. The 56-symbol fit remains unresolved.

An initial setup of the symmetry-constrained solver requested projection
domains for all 83 labels. A label absent from the control body has no
stored projection. Leaving those labels unconstrained by the cut tables
fixed the setup before search. The physical model still assigns all 83
cards to distinct slots at the split.
