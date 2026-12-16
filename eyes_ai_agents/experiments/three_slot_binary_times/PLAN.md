# Reduce the time variables on the first edge backbone

Pilot the first edge topology [0,1,0] from the frozen N983 catalogue.
Keep full E2 and all 30 H1 ties, mirrored routing, and cap38. Replace
the one-hot next-read times with binary values and exact unsigned domain
bounds. Arc and kind variables and the physical and repeat constraints
stay equivalent. Use canonical corpus, initially exposed, raw coordinates.

Validate both encodings against each other on all 520 tiny comparisons
and check a full pinned original 978000 edge-H source. Use the pinned
N825 PaInleSS container, 16 Kissat workers and the established local
HordeSat sharing configuration. 15s pinned and 120s blind plant native,
with a 25s outer margin. Run the full actual edge-H instance with the
120s configuration only after blind recovery gives an independently
verified 115-cell, 30-tie physical witness. Verify all returned native
assignments directly against every clause. Solver-only UNSAT would
remain preliminary. UNKNOWN is unresolved. No speedup attribution
across different engines or historical key claim.
