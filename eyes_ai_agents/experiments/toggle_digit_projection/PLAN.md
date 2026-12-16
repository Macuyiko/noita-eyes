# Minimum digit projection for an eye toggle

Test every subset of the three emitted-eye digits and the three
previous-eye digits. Raw 0 is external and supplies no context;
the first body read uses sentinel (-1,-1,-1) for previous digits.
A toggle is an arbitrary Boolean lookup on the chosen digits.
Use the four registered maximal windows, then full139 and both
repairs. Additionally require equal toggles across the entire
E4/E5 seam, so opposition at entry remains through the run.

For each projection, merge projected keys required to toggle
equally. A component must have odd parity in the two prefixes
for opposition to be possible. Enumerate all 64 masks under
each policy. Record minimum lookup support and the toggle count
on body observations. Independent graph and phase replay, plus
one projected-key positive and one constant negative fixture.
No random null, predictions, or claims about decoding. Full
1036 exposed cells, zero-based raw positions and half-open spans.
