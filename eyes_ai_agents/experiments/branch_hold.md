# N2222. Reuse at every departure still permits the ten-use minimum

All nine panels exposed, bodies [1,end) with zero-based raw coordinates. The input at raw t is stored at t-1. Fixed input slots, shared starting deck, read then shuffle with structural no doubles. No assumed plaintext ties, no language or numeric interpretation of the labels. N2221's lower bound of ten nonordinary uses applies.

## Physical construction

Keep N2221's ordinary cycles of lengths 25 and 58, 29 ordinary slots, eight exceptional slots, and dates. Refit the common opening deck and the state reached by the first exceptional move on the E1/W1/E2 path. All 37 slots occur. There are exactly five different permutations including the ordinary one. Each exceptional permutation is applied at two distinct branch points.

| Exceptional slot | Raw uses | Same move at slot | Raw uses |
|---|---|---|---|
| 77 | E1 W1 E2 at 3 | 82 | E5 at 21 |
| 43 | W2 at 6 | 52 | E4 at 21 |
| 47 | E1 at 25 | 76 | E3 at 10 |
| 4 | W1 at 25 | 42 | W3 at 6 |

The charts describe card positions at virtual time 0 under the ordinary move. At an event, compose the exceptional permutation with the incoming positions. All later ordinary reads in that chart impose allowed sets of destinations for those positions. Require the previous output to land outside the entire readable set. For the chart reached at 3 also impose the two later departures at 25.

Holding both N2221 parent charts fixed, every one of the 28 pairs has at least one source slot whose destination sets are disjoint, even if the child charts can change. One shared exceptional move also fails with arbitrary layouts at these dates. For example W2 and W3 would follow identical moves throughout, contradicting their deadline. This does not exclude other timings.

The heuristic tried at most 600000 proposed swaps across candidate pairings and did not find a key. The best reported penalty was five. That penalty is a heuristic score, not a count of clauses proved impossible. For that pairing, a one-hot permutation SAT model for the two parent charts and four exceptional moves succeeded after 44594 conflicts at a 100000 cap. All 1027 outputs match via both card-position decoding and deck replay. The code checks every move is bijective and every read slot lands outside the entire readable set.

## How much does sharing determine?

Retrospective single-cell tests, not independent forecasts. Hold the fitted parent charts, readable slots, assignment of slots to moves, ordinary permutation and dates fixed. Examine the six suffixes after the last exceptional read in W2, E4, E1, E3, W1, W3. The other pair sets the parent chart and is excluded. In each trial omit one of 585 outputs while supplying all others. Permit the exceptional move of the pair to refit. Compare to letting each of those two branches have its own permutation. In the fixed-input test supply the entire fitted input tape, including the hidden position. In the free-input test any ordinary input is allowed on both suffixes, including at the hidden cell. The 37 slots remain available but need not all be used in alternative fits.

| Supplied inputs | Exceptional moves | Unique outputs | Range of choices | Mean choices |
|---|---|---:|---:|---:|
| Free | separate | 0 | 71 to 81 | 77.36 |
| Free | paired | 0 | 54 to 73 | 63.84 |
| Fitted tape | separate | 421 | 1 to 38 | 8.37 |
| Fitted tape | paired | 536 | 1 to 9 | 1.55 |

Each output constrains the destination of one source slot. Intersect the sets from the observed reads and the guard. Starting with the verified permutation, a candidate edge can be in a perfect matching exactly when it participates in an alternating cycle or is already matched. Reachability gives every possible edge. Compare to explicit permutations in 24 generated six-slot graphs. Project feasible edges onto possible labels at the omitted cell. The 115 additional fixed-tape determinations depend on supplying unknown inputs. Even if the entire key were fixed, each of 29 ordinary inputs can be substituted independently at an ordinary cell with no effect on future states.

## Audit

Run python -B experiments/branch_hold.py for the saved key, exact matching comparison and oracle checks. See branch_hold.json for source and input digests and per-cell sets, and branch_match.json for the fitted key and its SHA256 digest. The fields actions give old to new slot, deck gives slot to label. No solver required for audit.

To rerun the exploratory search use branch_pair.py to generate branch_pair.in then compile branch_pair.cpp with g++ -O3 -march=native -fopenmp -static and feed that file to the executable from the repository root. The SAT run uses branch_match.py with python-sat and the recorded pairing. Parallel heuristic trajectories and solver versions can yield different examples. Preserve the recorded instance when replicating. No exclusions inferred from solver limits.
