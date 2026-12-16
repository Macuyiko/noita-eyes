# Determine how much of the ring is fixed by the omission differences

Compute the active-label rank matrix independently from the raw N933
windows. Row-reduce modulo 83 and group labels whose rank differences
are determined by a consistent right-hand side. For both exposed
controls only, obtain the true signed omission differences from
their generating rings. Enumerate the remaining free rank parameters
after anchoring one label, filter distinct ranks, and physically
check each completed active placement. Enumerate at most 83^2 free
parameter assignments per control, retaining all. The Eyes right-hand
side remains unknown. Report only exact conditional bounds there.
No ranking, further key search, language or held-out prediction.
