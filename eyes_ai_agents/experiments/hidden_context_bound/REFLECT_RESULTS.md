# Reversible counters with a direction bit

An abelian counter with a direction bit still needs at least
100 observed states under full N577 input ties, or 98 under
entry-trimmed ties. If any of the three longer relative
moves reverses direction, the bounds rise to at least 101
and 100 respectively. Certain sign patterns require up to
104 and 102. These are bounds, with no key at those sizes.

The model multiplies the state by a fixed group element per
input. A direction reversal inverts the abelian counter
coordinates. The output can map different states to the same
eye. For each of the 16 possible direction patterns, an open
path with identity product or a closed path with odd reversal
parity forces an additional duplicated eye. All path and
hitting searches stayed below their caps. The sign of the
stutter does not change the bound in this search.

Every retained certificate was checked against raw edges,
then checked independently with literal basis rotations in
two finite dihedral groups. A 96-state planted control with
two reversing relative moves gives no false certificate.
All 1036 cells loaded, and all test windows were already
exposed. Input and code hashes are in reflect.json.
