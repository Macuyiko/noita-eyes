# Card routes give a necessary input recurrence at each ciphertext return

In the three-slot model, input u emits the card at its head and
sends it to its tail. Excluding the emitting move, input u has
two possible card moves: tail(u) to its attachment, and attachment
to head(u). Across all inputs these directed edges form an
undirected tree on the 83 slots. Between consecutive emissions
of a card, that card follows the unique directed route from the
first input's tail to the last input's head. If the route does not
exist, or its edge labels cannot occur in order in the intervening
word, the proposed endpoint inputs are impossible for that chart.

This also gives a constraint before the chart is known. If the
first edge leaves by the tail's own attachment, the first input
has already occurred again between the two emissions. Otherwise
the first edge enters the head of an attached child. From there
every non-emitting move goes to another head. The last such move
is made by the input that later emits the card. Thus **at least
one endpoint input occurs strictly inside every ciphertext return
span**. The argument assumes consecutive returns of the same
ciphertext label and holds for arbitrary deck labeling.

Each span forces a consecutive-input repeat arc touching that
span's start or end. Two nested or disjoint return spans with
distinct starts and distinct ends cannot use the same arc.
Contiguous-return intervals also have this property when one
ends exactly where another begins. A dynamic program finds a
maximum noncrossing subset under these rules. Each of E2 raw
[41:71) and [76:106) has five ciphertext returns, of which three
have disjoint eligible arc sets. Each 30-cell word must therefore
contain at least three input repeat arcs and at most 27 distinct
inputs. This uses each ciphertext window separately without
presuming the H1 equality policy. The full E2 bound is 16 arcs,
which is weaker than the 41-input alphabet bound for 115 cells.

Controls cover 107,520 physical traces, 35,488 checked card
routes, and 500 exact small packing comparisons. Canonical 1,036
cells exposed, explicit raw-3 body, zero-based header-inclusive
coordinates. No actual attachment chart or plaintext is recovered.
