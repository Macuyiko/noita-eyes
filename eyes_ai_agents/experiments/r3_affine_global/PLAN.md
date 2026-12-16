# Global affine-state recovery on the compact N1155 control

Use the same compact affine trigger and fixed stride and width as the
second N1155 control. Train on all 785 cells in its seven preset panels,
with its same shared-shape constraints. W3 and W4 remain completely
outside the model. The starting deck and trigger positions are unknown.
This narrower compact-trigger test supplies no statement about arbitrary G.

Represent the entire deck state by an affine map from current head to
initial slot and one variable per label's initial slot. Share each
parent's outgoing state across all of its children. Encode the exact
modular transitions linearly with bounded wraps. Compare two exact
encodings of the product of a state multiplier and a read head:
native integer product and a six-bit head with reified linear products.
Use the valid single-label root domains as redundant constraints.

Run an oracle check with true trigger positions at 16 workers for at most
30 seconds. Then run both blind configurations at 16 workers for at
most 85 seconds each. Retain native progress, active-search timestamps
and branch counts. A physical fit passes only if it recovers the whole
generating chart and both reserve input tapes. The plant and all its
data have prior exposure, but the reserve remains outside fitting.
If neither run recovers it, leave the real target gated.

Independently check the whole physical control and model equations,
including reduced exact cases for the product formulation. Test whether
the true trigger schedule uniquely determines the deck using its
literal slot domains. A nonunique chart would diagnose a separate
information limit. Unknown solver status is not an exclusion.
