# Full-W1 recovery from the bridge

Keeping a previously fitted bridge head word fixes the
initial slots of every card seen in W1[40:96). Exhaustive
placement of the other labels yields these exact maximal
extensions. Each row has a single Pareto-optimal pair.

| Frozen word | Left | Right | Longest interval |
| --- | ---: | ---: | --- |
| All 26 pairs | 6 | 0 | [34:96) |
| Gap 11 | 5 | 1 | [35:97) |
| Gap 12 | 6 | 1 | [34:97) |

A separate literal-deck enumerator excluded one additional
cell on either side independently and replayed every
maximum. A tiny oracle also compared against full
permutation enumeration.

Freeing the bridge heads, the centered CP-SAT model timed
out on its planted case and all three full-W1 cases at
75 seconds each. The staged [24:103), [12:103), and
[0:103) all26 solves also timed out. No native exclusions.

The guided deck search recovered a full 103-cell planted
witness with all26 ties, from a random deck, but no unique
historical key claim. On actual W1 at K=41 it found:

- A deck with every head tie and two forbidden heads,
  raw 98 at head 42 and raw 99 at head 44.
- A different deck with all 103 heads inside the window
  and one failed tie, normalized offset 18, which neither
  Caboose gap removes.

The beam and restart searches did not close the gap. An
independent literal auditor recomputed every stored score
and replayed the zero-cost planted witness.

A post-hoc wider-window check found an exact full-W1
physical key at D=33, S=8, K=45 with all26 ties. Forty-five
is the smallest circular read window among these all-tie
incumbents, not a global minimum. This width gives up the
universal no-double guarantee. The frozen raw0 deck
replays only 25 E1 and 18 E2 cells, and fails immediately
on E3, W3 and E4. With the W1 post-first-read deck used
as a common body reset it replays 24 cells of each of E1
and E2 and just four in each other non-W1 panel. Thus
this fitted W1 key does not transfer to a common reset.

All 1036 previously exposed cells loaded. Exact hashes
and raw zero-based header-inclusive coordinates are
recorded. No full corpus key or plaintext recovered.
