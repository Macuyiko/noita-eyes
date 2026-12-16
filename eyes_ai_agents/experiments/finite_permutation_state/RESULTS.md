# Finite reversible state without a deck assumption

A shared-reset deterministic transducer has a bijective
readout at each state and one state permutation per
input. The tests impose the registered and Caboose
input ties conditionally, separately for each gap and
raw0 framing. The trimmed policy removes both E4/E5
overlap windows and the first cell of every retained
window, including Caboose.

Both trimmed policies have four-state physical keys
in both framings. Both full policies have five-state
physical keys in both framings. The exact table model
reports infeasible at four states for every full
policy. Thus the tested model's state minimum is four
for trimmed ties and five for full ties. The lower
bound for trimmed ties has a four-clique certificate.
The full-policy four-state exclusions are native
CP-SAT results. An independent state-only relaxation
fits four states and cannot certify those exclusions.

The factored recovery solved both trimmed six-state
cases by assigning exit states and then edge-coloring
the resulting bipartite multigraph. Its distinct-tag
restriction fails at four states, although the exact
model finds keys there. Both native encodings replayed
their planted examples.

Input alphabet constraints follow independently of
state recovery. One input can emit at most H distinct
symbols in H states. Two required output sets with
union larger than H demand distinct inputs. The
certified clique/coverage lower bounds are:

| State count | Full ties | Trimmed ties |
| --- | ---: | ---: |
| 4 | 44 | 26 |
| 5 | 34 | 20 |
| 6 | 18 | 18 |

The bounds are identical for the two gaps. An exact
cover formulation found inventory covers but timed
out before improving the certified lower bounds.
No claim of an optimum alphabet size is made.

All five-state full-policy witnesses use 83 input
codes. All four-state trimmed witnesses use 83.
Their frozen decoders reproduce at most one of the
43 full-policy groups omitted from the trimmed fit.
This is a retrospective test of withheld ties with
all ciphertext used in fitting. It distinguishes
physical compatibility from a predictive cipher
construction. The independent audit verified all
saved physical keys, graph and inventory certificates,
and omitted-tie counts. It does not certify native
UNSAT search trees.

All 1036 cells loaded and previously exposed. Raw
positions zero-based and header-inclusive. No
meaningful plaintext or historical key recovered.
