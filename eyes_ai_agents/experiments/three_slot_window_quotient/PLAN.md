# Exact alignment without naming individual input chains

Use the fixed N977 recipe, full raw-3 panel bodies, and independent
starting decks. Keep N978's mirrored routing, capacities and ciphertext
constraints. Align the categories and consecutive-use arcs internal to
each contiguous input window. Remove N978's integer input names, root
introductions, and all-different input-name constraints.

An input shared by cells within a contiguous window must have a path of
successive uses entirely in that window. Consequently equal types and
internal arcs are equivalent to equal words up to an injective within-pool
renaming of generic inputs used in that window. Extend this partial
bijection arbitrarily over unused pool names. For H2 and H3 jointly,
choose E4 names as reference, then independently rename E5 and W4.
The graph of inter-panel constraints is a tree. No assumption about
encryption before raw3 or any common deck. The algorithm does not apply
this argument to H1, which is an alignment within one panel.

Run H2 and H3 separately and the full H2/H3 joint case using the same
N978 seed 978001 plant projected to the applicable panel group. Use
pinned validation (one worker/15s), then blinded capability gate and
only if it passes actual Eyes (16 workers/75s each). Reuse the same
solver parameters across groups. Physical replay and every designated
tie must pass. Verify the renaming characterization separately by
exhaustive tiny words. UNKNOWN is unresolved. Require a checked proof
for exclusion. Exact actual coordinates are zero-based,
header-inclusive and half-open. All 1,036 cells previously exposed,
with no forecast or historical plaintext claim.
