The first tiny preflight asserted the83-card nonwrapping xyx decrement
also for even-sized toy arrays with m=L. Those toys allow index0 to wrap
to L-1. initial.py preserves that version. The tiny assertion was corrected
to the modular formula, with the nonwrapping assertion retained when m<L.
No target was evaluated before this correction. The actual83-card model,
its graph constraints and budget are unchanged.
