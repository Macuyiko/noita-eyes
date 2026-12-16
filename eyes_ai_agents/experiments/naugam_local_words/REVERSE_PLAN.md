# Reverse pass after the frozen forward screen

Keep the forward results intact. Apply a second 200,000-node search to every
forward UNKNOWN in all three datasets. Process them in forward result order,
with the same 120-second guard per dataset. Controls receive the same rule
and budget. All forward outputs were exposed before this step.

The reverse step locates the emitted card at j=h+D+S in the post-deck.
Swap j with j-D and rotate left S. The read window is the old head
window translated by D+S. Relabel slot coordinates by subtracting that
constant, which preserves the steps and puts the window back at 0..K-1.
The reverse oracle therefore searches the reversed equality pattern with
offsets -D and -S modulo 83 and an arbitrary entry deck.

Validate reversal independently by undoing actual forward steps, then
convert every returned reverse witness to a forward head sequence and
entry deck and replay it. Check reverse equivalence on all small patterns
from the forward preflight. A target exclusion requires an independently
audited exhaustive certificate. If both directions reach their caps, keep
the pattern unresolved.
