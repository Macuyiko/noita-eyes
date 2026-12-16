# Untested propagation change; no new search or result

The even stride2 preserves reserve parity. A complete q must put exactly41
tokens in each parity. N184 only enforces distinct positions and support union;
it does not propagate the capacity needed by the remaining tokens in the
other parity. Its source gate failure is unchanged.

A candidate necessary predicate is N47's two-bin richness capacity, now for
the FULL82-token IV framing and support cap30. At a partial placement let e/o
be assigned rank counts and E/O occupied support counts in each parity. If
there is a completion with capacities A/B, A+B<=30, then E<=A, O<=B. Every
remaining token with richness r (distinct 2*t mod82) must be assigned an orbit
with capacity at least r. Consequently none may have r>max(A,B), and counts
with r>B/r>A cannot exceed remaining even/odd rank slots41-e/41-o.

These conditions solve only a two-bin capacity relaxation. They do not prove
translated-pattern placement. They must include ALL unassigned tokens,
including zero-richness tokens, not just the next search variable. Derive and
exhaustively validate the predicate, with arbitrary partial assignments and
small composite moduli, before using it for pruning or proof certificates.

If implemented, freeze a new protocol, fresh source seeds and the SAME branch
budget before running anything. Preserve N184's failed all-four gate. Do not
silently run its actual stride1 branches or call the old timeout an exclusion.
