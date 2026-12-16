# Readout capacity and reduced input alphabets

The four-state exclusion for both full alignment policies
has a direct readout proof, independent of CP-SAT and
without any assumption about how the state updates.
One input can emit at most four symbols in four states.
Distinct inputs whose output sets contain the same eye
must emit it in different states, by local reversibility.

- Gap 11 requires five sets containing eye 77. The sets
  are {8,72,73,77}, {16,34,42,77}, {33,62,77},
  {41,77,79}, and {61,65,73,77}. Each pair has union
  larger than four, so five different inputs must emit 77.
- Gap 12 requires three distinct four-output sets
  containing eye 26. They are {10,26,28,78},
  {15,24,26,79}, and {16,26,42,67}. Each exhausts its
  input's four states. Three further sets containing 26,
  {21,26,73}, {25,26}, and {26,54}, are outside those
  saturated sets and have a five-symbol union. They
  require at least two more inputs emitting 26.

The integer dual audit independently verifies these
contradictions from the corpus-derived requirements.
It also proves the following exact minima for readout
tables alone, using integer lower certificates and
explicit bipartite matching constructions:

| Ties | States | Gap 11 | Gap 12 |
| --- | ---: | ---: | ---: |
| Full | 4 | Impossible | Impossible |
| Full | 5 | 34 | 34 |
| Trimmed | 4 | 36 | 36 |
| Trimmed | 5 | 26 | 25 |

Static readout witnesses cover the required output
sets and are injective within each state. They do
not impose state chronology or supply decoder keys.

The six full-chronology trials used raw0 external.
Five states with full ties and cap37 or45, and
four states with trimmed ties and cap37, all timed
out in both gaps. The planted 37-code machine also
timed out when its key was hidden. With the supplied
table hint, the solver produced a literal 37-code
replay. This checks the encoding but does not
demonstrate blind compact-key recovery. No timeout
was treated as an exclusion.

All 1036 previously exposed corpus cells loaded.
Coordinates zero-based and header-inclusive. Exact
prices, raw groups, static witnesses, and hashes are
recorded in the result files. No plaintext recovered.
