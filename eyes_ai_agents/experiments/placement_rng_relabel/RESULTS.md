# Arbitrary bin relabeling cannot rescue the direct RNG stream

An invertible relabeling preserves equality of all pairs of
symbols. E1 raw[25:49) was selected as the 24-cell E1 body
window with the most repeat positions, then shortest repeated
pair and earliest start. The producer enumerated all
2,147,483,646 nonzero states at the chosen repeated-pair
anchor. 25,869,336 states passed that one equality. Zero
passed the full window.

A separate direct forward audit starts at the first cell
of the window and enumerates all states again. It checks
each raw equality and inequality literally, without the
anchor or reverse recurrence. Its exact count is also zero.
The planted relabeling and small brute-force comparison
passed. The initial producer run stopped before the scan
because the anchor selector did not handle all-distinct
windows. Assigning those windows a default repeat gap
corrected the selector.

This excludes a direct N530 stream even under an arbitrary
fixed permutation of the 83 bins and arbitrary panel start.
It applies to either framing because the selected window
is interior. It uses the N530 scale and only skips immediate
repeats. Other generator uses remain open. All 1,036 cells
were previously exposed. Raw coordinates are zero-based,
header-inclusive and half-open.
