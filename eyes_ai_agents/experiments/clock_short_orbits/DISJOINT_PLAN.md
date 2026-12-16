# Enforce disjoint ciphertext labels between clock orbits

For every length through 22, exhaust the canonical head
sets at its standalone minimum, minimum+1 and minimum+2
where the width is below the length. Collect the labels
that can occur in at least one full orbit matching.
For a fixed head set with a full rank matching, any label
with an incident edge belongs to some full matching:
an unmatched label can replace the label at its incident
rank. Thus the label union is exact for that head cap.

Add a type (length, head cap, eligible labels) for each
finished census. The next larger head cap uses every
label as an optimistic fallback, so higher supports remain
represented. Assign every ciphertext label once to an
orbit type and require that each type's occupancy is a
multiple of its length. Minimize total heads. This still
relaxes simultaneous membership within each orbit. Preserve
all first-pass observations, no language or repeat ties.

Use 40 million candidate sets or 35 seconds per census,
and 16 CP-SAT workers with 30 seconds per partition.
Any unfinished census falls back to all labels at that
width. Check the eligibility union against tiny complete
rank enumerations, and retain every label's true type in
the two physical plants. Report proven bounds separately
from relaxed witnesses. Both reset framings used full data.
