# Exhaustive local repair after stochastic map search

Keep the N1176 train/reserve split, admitted domains, flag information and
profiled objective. On both exposed fixtures use three fresh privileged
starts with 4, 8 and 12 legal disjoint swaps, one fresh randomized matching,
and the best exposed randomized endpoint from the annealer. Start seeds
117650 plus case/start indices. At each step score every legal single swap.
If no improving swap remains, score every legal oriented three-cycle once
at that key. Take the best strict improvement, using lexicographic order
for ties. Search at most sixteen complete swap scans and two complete
three-cycle scans per start on twelve Numba threads. No reserve enters
selection. Check all returned keys and compare against the original
objective independently. A cap or local minimum leaves global recovery
unresolved. A successful privileged start remains a basin measurement.
