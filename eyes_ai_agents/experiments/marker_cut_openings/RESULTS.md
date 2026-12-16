# Cuts at 0 and 27 do not recover a shared opening

None of the 24 proposed marker configurations yielded even one
shared initial symbol across all applicable panels. The census
tested 0, 27, and either label as interchangeable markers, in both
directions, with or without one intervening cell, on both full and
body-only cycles. Where a panel holds both markers, either was
allowed. Panels lacking the chosen marker were outside its group.

Every marker group has an opening of at least two common symbols
when cuts are unrestricted. The three panels bearing 27 in the
full view share an opening of up to 20 symbols with unrestricted
forward cuts, yet share zero after their 27 cuts. For all nine
panels together, unrestricted cuts give exactly one common
forward bigram, 66, 5. It occurs only at raw indices 1 and 2 in
each panel. The backward census gives precisely its reverse.
There is no second literal common opening of length two or more
elsewhere on the tested cycles.

This rules out the specific combination of a marker-defined cut
and a shared literal reset opening. Cuts leading to different
openings, or stateful encodings with different ciphertext for the
same input, are outside the test. No cut was treated as a plaintext
hint. Equal-frequency labels 7, 12 and 53 were evaluated on their
own unchanged panels for context, without statistical significance
claims. The original positions and all words were already exposed.

The checker independently recomputed all 48 marker and comparison
cases and the four all-panel censuses by direct prefix comparison.
The producer agreed with exhaustive cut tuples on 64 small cases.
All 1,036 cells were loaded and hashed. Body-only results explicitly
omit the first cell of each panel. Coordinates remain raw, zero-based
and header-inclusive. The cipher remains unsolved.
