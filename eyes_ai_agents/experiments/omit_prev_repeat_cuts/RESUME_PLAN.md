# Finish the catalogue using nested read windows

After the original batch job ends, consider its unrun rules only.
Try width 37 before width 27. Both omit the same previous card and
use the same rank-zero trigger. For a fixed stride and exact trigger
permutation, the width-27 inputs are a subset of the width-37 inputs.
A completed wider negative therefore closes the smaller rule too.
Do not apply this deduction to a different width-dependent trigger
permutation or to a cap.

Reuse the one-cell native encoding and the same 25-second and
150-million-node per-rule caps. Use the same positive control,
12 workers, 32-rule batches and a 240-second soft budget. Store the
original and resumed results separately. Retain any unrun or capped
rules explicitly.
