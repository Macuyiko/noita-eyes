# Projective cycle completion under unknown renumbering

Use the direct partial maps from N491. Enumerate projective
cycle types on 84 points using the identity and all nonscalar
companion matrices for trace and nonzero determinant over F83.
A nonscalar 2-by-2 matrix has a cyclic vector and is conjugate
to its companion, so this covers every cycle type.

For a partial bijection, a closed cycle must occupy a host
cycle of exactly its length. Each open path must occupy
consecutive positions in a host cycle, with multiple paths
allowed in one cycle. Test exact packing of path vertex counts.
This completely decides a single map with arbitrary labels.
Also test each reduced partial composition through length five
for individual completion. A failed word excludes a shared
projective action, while per-word completion alone does not
give a common renumbering.

Use registered maps and both Caboose gaps separately. Include
all registered subsets, replay an admitted projective embedding
and a planted incompatible cycle. Audit cycle enumeration,
path decomposition and raw witness replay independently.
Full1036 exposed via N491 maps, no holdout or plaintext claim.
