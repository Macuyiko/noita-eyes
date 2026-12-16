# N434. Card-map predictions at the seam window edges

All five local branches allow both matching and mismatching
the first left-edge pair, 11 to 53. Thus this edge cannot
supply a prediction or select a branch.

The right-edge pair 4 to 72 is impossible, but the seam
mechanism adds nothing to that exclusion. The fitted right
run already maps 4 to 60 at E4 raw 70 and E5 raw 71. A
single bijection cannot also map 4 to 72 at the following
edge, E4 raw 98 and E5 raw 99. The joint two-edge extension
fails for the same reason.

The independent checker replays all SAT witnesses and
verifies the direct right-edge contradiction. Both fringe
cells were outside the local fitted runs but were previously
exposed. The result gives no new identifying ciphertext
prediction. Full 1036 cells loaded, raw0 external.
