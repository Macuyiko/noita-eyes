# Physical solve for the supplied swap-and-rotate parameters

Freeze D=33, S=8, K=41, ring size 83, with the literal
read/swap/rotate order. Use exact co-rotating positions for
each observed card from reset to its last appearance. At a
time step every card is moved by the same two selected slots.
Allow arbitrary initial deck orders. Positive control uses
shared reset, randomized unknown deck and inputs on three
panels, two-thirds calibration with frozen key replay of
remaining cells. Also check a small brute-force oracle.

Target cases: common reset across all nine panels with
raw0 included or external, no plaintext ties, calibration
raw[start:floor(2*n/3)) and reserve through the panel ends.
Separately solve continuous W1[40:96) with all 26 paired
heads tied, and with only 24 tied for each Caboose gap.
The W1 span has an arbitrary entry deck and does not use
any initial reset assumptions or prediction split.

Fixed CP-SAT budget 45 seconds per case, two workers.
Run actual exploratory cases even if plant recovery times
out, with native UNKNOWN never interpreted as exclusion.
In SAT cases independently encode and decode with literal
slot rotations. Physical replay plus frozen reserve needed
for a candidate, and coherent plaintext remains required.
All 1036 target cells loaded and previously exposed.
Zero-based, header-inclusive, half-open coordinates.
