# The 41-code landing-skip case reduces to 20 codebook shapes

The Eyes' two-way 17↔36 transitions force an antipodal pair of
nonzero jumps. An affine change of rank takes those labels to
positions 0 and 1, so the codebook must contain 1 and -1. In the
82-cycle of doubling these occupy indices 0 and 41. Their neighbors
are unavailable, leaving two separate paths of 38 vertices.

A codebook with 40 nonzero entries must take 19 entries from each
path. Each path has exactly 20 independent sets of size 19.
There are thus **400 normalized codebooks**, each also using zero.
An independent enumeration by the two paths agrees with the
primary enumeration by cyclic gap lengths.

There are only **20 shapes up to multiplication** of the codes.
Every allowed book has two doubling gaps of length three and 38
gaps of length two. A single gap of length four would keep the
whole book on one parity and cannot contain both antipodes.
Up to cyclic rotation and exchange of the length-three gaps,
their separation in the list of 40 gaps ranges from 1 to 20.
This classification covers every arbitrary ring in the 41-code
case, with no assumption about glyph-derived orders.

## Rank propagation

All 400 codebooks survived the necessary-condition test on the Eyes
and on both matching planted controls. The tests used every transition,
and tested all-different matching on the resulting rank domains.
No label other than 17 and 36 had a singleton domain. The Eyes
domains retain between 6,094 and 6,321 label–slot possibilities,
depending on the codebook. Perfect matching checks distinctness
within those domains, while a simultaneous fit must still satisfy
all transition relations under the same matching.

Both generating books and rings pass their respective domain checks
and independent full physical replays. The generators used opposite
ends of the antipodal-pair count range and deterministic paths through
the four observed anchor triples. The audit verifies the full book
inventory, the 20 scaling classes and 1,200 finite transition-support
cases. Singleton eliminations can carry over to the following sweep.
The controls establish survival under propagation only.

All 1,036 exposed cells of each dataset were loaded. No plaintext
ties were assumed. Coordinates are zero-based, header-inclusive
and half-open. See result.json and audit.json for exact input,
key and code hashes. There is no compatible Eyes ring witness,
exclusion of the 41-code case, or recovered plaintext.
