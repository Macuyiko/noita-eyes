# Trace the source of the marker ordering

Source-exposed exact audit, no new cipher proposal. Sole corpus full1036
data/corpus.json SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only raw position[0:1] perpanel used for ordering; fullbody kept and unused.
Zero-based header-inclusive coordinates. All targets previously inspected.

Fixed external rule from initials.py: a marker a may precede b exactly when
its first base5 digit equals b's middle digit plus1. Evaluate all9 cyclic
rotations of canonical order; if exactlyone has all8 links, derive its order
without using third digits. Then read third digits into BWT last column and
invert at row0, which represents the chosen first trail item. Verify exact
forward BWT roundtrip. BWT interpretation and row0 convention remain model
choices; cyclic start uniqueness is only conditional on the canonical order.

Budget:9rotations plus complete DFS of all directed edge trails using each
of9named markers exactlyonce (<=9! orders), fixed same successor rule. Count
all trails, record first-item counts and how many give the observed lastcolumn
and exact row0!Fi. This is a finite scope audit, not a significance test or
proof of historical freezing. No fitting, language scoring, body decoding,
new topology/rule search, alternate characters or starting-row scan.

Mechanics controls: before actual, distinct directed edges AB,BC,CA have
three valid cyclic permutations; a disconnected pair has none. BWT inversions
of fixed supplied fixtures must roundtrip. Independent checker enumerates
all9! permutations rather than producer DFS and uses matrix inversion versus
producer LF. Global third-digit relabelling must leave ordering unchanged;
it need not preserve ASCII output. No statistical null/control p-value.
Do not import or execute external code. Retain the exact retrieved defining
files as read-only source observations, with download receipts/hashes.
