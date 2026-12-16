# All constant rotations, after the unit-stride result

The fixed left1 result requires a66-position contiguous read window for
each payload offset0,1,2. Keep it unchanged. Now test all81 strides k0..80
on the same81-active/two-hold architecture, including no rotation. Before
first output at t, an initially active card at q occupies(q-k*t)mod81.
Initial holds retain the original generous relaxation. No input equality,
language or alphabet prior. The window remains contiguous; scattered read
positions are not covered by this extension.

For fixed stride/framing, domains grow monotonically with window m. Use
binary search over m1..81 (at most7 matching predicates plus endpoints)
to find the exact relaxed minimum. Retain a perfect matching at that
minimum and a Hall deficit immediately below it. Monotonicity proves the
whole1..81 frontier. Budget243 such finite frontiers, no native solver or
parameter fitting. Across strides report every minimum, not only a selected
best case; the global minimum is a necessary window-width bound only.

Controls: nine fresh37-window physical sources with strides0,1,2,3,9,27,40,54,80,
common arbitrary initial decks, routing pmod2, target h1 lengths. No coverage
conditioning. Same complete frontier procedure; true key domains must
retain truth and minimum cannot exceed37. Tiny arrays n3..6, all valid
m/strides and six-input words verify the invariant. Independent checker
rebuilds boundary domains from raw first-hit times, checks each matching
and Hall set, and regenerates source hashes with unrotated active indices.

Full1036 corpus, already exposed, no heldout prediction. Coordinates raw
zero-based/header-inclusive/half-open with named payload offsets. Earlier
unit-stride outcome is not changed if a wider stride family survives.
