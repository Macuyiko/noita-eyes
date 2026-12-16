# Frozen joint test after individual cycle checks

All nine individual maps pass. H1 permits exactly 168 affine elements
of one cycle type (two fixed flags, nine 2-cycles, sixteen 4-cycles).
H2 permits 608 elements; H3 permits 420. Before using symmetry, verify
that all 168 H1 elements form one conjugacy class under the enumerated
1344 maps. Fix its first representative by simultaneous chart conjugation.
Enumerate all 608*420=255360 remaining relative-frame pairs, separately
for offsets 0/1/2. No additional geometric assumptions or initial blank
placement are imposed in this necessary relaxation.

For each pair, propagate candidate chart images over the union of the
three directed partial maps. Start with token30, which H1 fixes, so its
image must be one of the representative's two fixed flags. Reject on
any inconsistent edge or duplicate assigned flag. If its connected
component embeds, test the remaining components by exact disjoint image
packing, assigning each root all 84 possibilities. Stop at the first
complete chart; exhaust all pairs for an exclusion. Budget 180 seconds
per case, external guard 600 seconds for six cases total. Timeout is
UNKNOWN. Record all tuple counts, nodes, and any chart witness.

Three fresh positive geometry controls, one per offset: same three
partial-map domain sets, fixed H1 representative, H2/H3 drawn once from
their frozen allowed sets with seed844100+offset. A seeded common
chart places token30 on the first H1 fixed flag, then randomly fills
the other 83 locations. Build each partial map by restriction of the
three conjugated affine actions. These are geometry controls, not full
physical encryption histories or null controls. Apply the same candidate
sets, conjugacy normalization, enumeration and per-case budget, without
truth pins. Directly verify source truth too. All target already exposed;
no plaintext key or unseen prediction is attempted.

Independent audit must reconstruct the flags and affine actions separately,
check the conjugacy normalization and initial-slot maps using literal
boards, and verify exclusions by a different propagation method. A
necessary-component contradiction suffices to exclude a full chart.
If any main component embeds, do not claim exclusion from this shortcut;
audit the full remaining-component packing or report UNKNOWN instead.
