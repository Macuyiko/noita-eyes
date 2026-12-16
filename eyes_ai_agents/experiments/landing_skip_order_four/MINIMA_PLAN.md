# Exact projected minimum skip positions

The two all-ties target projections passed with one and
three skipped output positions. Freeze these as upper
bounds for the ordinary and skipped {25,45} branches.
Enumerate every observed-mode assignment within those
bounds. In the skip branch the two occurrences with
endpoints {25,45} are already skipped. Check all
remaining zero- or one-position changes over the
all-ordinary starting trace. A mode flag can be changed
for one position only when it occurs at exactly one
output location. A return flag and a nonreturn flag are
distinct. Check all assignments with complete forced
merges, four-cycle closure and propagation of globally
shared bits. Ignore unused bits until forced by a map.

Report every surviving skip set and exact rejected
baseline certificate. Validate the same deterministic
checker against both planted key mode assignments and
compare with the earlier SAT projections. Prove
lower bounds only for this model and exactly all 93
proposed ties. The upper bounds concern the projection,
because no full book is completed. Use all 1,009
emissions and exposed input hashes.
