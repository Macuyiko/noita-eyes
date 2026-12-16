# N2240. The trigger card has a short list of routes

N2239 model unchanged. Common reset at raw 1, all coordinates zero-based
header-inclusive. The nine panels were already exposed. No plaintext
ties or predictions. The pilot uses [1,40), the argument uses [1,29).
H contains 0 and no two cyclic neighbors, in units of one rotation.
At input 0 a swap with the previous numeric input slot is optional.
There is no swap on the first input.

## Why this works

From the N2239 fork at 52 exactly one of E2 and W1 swaps at raw 25.
A victim moved to 0 at step j goes to 1 after rotation. Until j+83 it
can only advance normally or be sent back to 0 as a victim again.
It cannot be read at 0 during that time. Consequently the card read
at 0 at 25 has never been a victim in that panel. It can only have
changed course at a previous read of that very card at 0.

* E2 swaps. Then 2 belongs to H, 3 does not. Card 69 is fresh at 25.
  It started at 59. In W2 at 6 it either reads at 64 or was last
  displaced at 4 (delay 2). A displacement up to 2 is shared with E2,
  delay 3 is forbidden and so is delay 1. At 4 the previous input
  must therefore have been 62. A displacement at 3 before 4 would
  leave the card at unreadable 1. Thus H contains 62 or 64.
* W1 swaps. Then 3 belongs to H, 2 and 4 do not. Card 29 was read at
  7 and 21. Enumerate which of those reads swapped it. Write t for
  its first swap time, one of 7, 21, 25. At raw i before that swap
  it occupies i-t modulo 83. At any swap u followed by the next swap
  v the preceding input at u-1 must be 83+u-v. In particular slot 79
  is required either at 21 or at 20.
  E3 reads 29 at 8. Its undisplaced position would neighbor W1's
  read at 7, hence it must have moved. The last victim event is at
  j=3 or 5 since 1, 2 and 4 are forbidden delays and the first two
  steps are shared. There cannot be two events from 3 through 5
  since the intervening delay would be 1 or 2. Thus both 8-j and
  83+j-t belong to H. When t=7 and j=5, E3 reads 75 at 4 from
  81 while W1 reads 75 at 6 from 65 or 69. Both are fresh and too
  high to come from a prior victim event. Their positions must
  differ by +2 modulo 83, a contradiction.

lag_route.py counts the union of the allowed patterns by keeping the
last selected slot, remaining size, odd-gap count capped at four and
patterns still possible after skipping slots. A 15-slot exhaustive
oracle checks the counter. A forward one-card check independently
checks the possible starting slots for the triggering card. Counts at
37 are 446958525 excluded by routes, 74391460 by N2239 and 479810067
by either. These are counts of normalized layouts, not probabilities.

## Prefix pilot and audit

lag_cube.py used 250 conflicts per ten-gap prefix on maximal layouts
(gaps 2 or 3), with eight workers. Five UNSAT and 1019 unknown. Ten
threes cannot fit 37 slots. Each of the other four UNSAT prefixes
has nine threes, leaving only twos for a 37-slot completion. They
are distinct and pass the route filter, with nine odd gaps each.
Hence combined exclusions total 479810071 out of 886163135. The
406353064 remaining are unclassified. No key is claimed.

Run lag_cube.py, lag_route.py and lag_route_control.py in order with
uv run --no-project --with python-sat python -B from the root.
The last pins seven generated decks and input paths with the same
fork timing under the maximality and prefix clauses, including all
five excluded prefixes. This tests preservation of known keys, not
blind recovery. Seeds, layouts and hashes are in lag_route_control.json
and lag_route.json. Changing the start, guard or trigger rule can
invalidate the bounds. The constant-shift paperclip of N2067 is a
different model.
