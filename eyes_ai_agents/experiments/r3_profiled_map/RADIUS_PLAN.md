# Measure how far the exact local repair reaches

Keep the same two controls, score, training domains and reserve split.
For each of 16, 20, 24, 28, 32 and 36 legal disjoint swaps, use two fresh
perturbations of the generating map, seeded 117800 plus case/start index.
Use the same exhaustive best-improvement scans. Increase the swap scan
cap to 48 so a success from the larger distances can be recorded. Keep the
two complete three-cycle scans cap and twelve Numba threads. Report each
draw separately and keep the reserve untouched until key selection.

These are oracle starts, not a model of attainable historical keys.
Check every endpoint and full replay independently. Distinguish capping
from an exact one-swap and three-cycle local minimum. Two draws per depth
are descriptive and cannot establish a guaranteed basin radius.
