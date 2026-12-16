# Lag-two read equalities

Use P4/0 and P4/16 from N397. If the emitted cards at raw t
and t+2 match, and the emissions at t and t+1 have the same
hidden destination, the involution at t+1 puts the t card into
its own read head. Thus t+1 and t+2 share a symbol. Merge all
such groups, including previously unassigned cells. Propagate
normal and inverse transport. One closure per rule, 128 forward
and 64 inverse sweeps. Verify on planted reversible hidden swaps
and independently check raw coordinates and collisions. Full
1036 cells loaded, raw0 external, exposed, no language fit.
