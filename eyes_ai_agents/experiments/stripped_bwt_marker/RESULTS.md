# Panel headers as positions of stripped BWT markers

The first three Eyes panels rule out the tested stripped-marker
Burrows–Wheeler format. E1 and W1 leave 9 zero-based and 11 one-based
settings. E2 rules out all 20.

The construction would append a unique marker to each input panel,
apply a cyclic Burrows–Wheeler transform, remove the marker from the
last column, and store its position as the header. Inverting a
candidate restores the unique marker at the header's position and
follows the stable last-to-first permutation. The unique marker
rules out periodic input, so the permutation must be one cycle.
The earlier N260 test used the header as a row index in an intact
column. This test changes the column by reinserting a marker.

Every panel uses the same alphabet order, marker rank, and index
convention. There are 84 possible marker ranks between the 83 regular
ranks, including both ends. The stored number is either the raw
zero-based insertion index or that index plus one.

An initial pass used 443 rank permutations from the previous
arithmetic atlas. Arithmetic affine normalization can change a
collation. The final scan retains those charts and adds actual
numeric, reciprocal and quinary lexicographic orders, for 1,316
distinct permutations. It tests all 221,088 descriptions per case.
All 1,036 symbols are loaded. Raw 0 is the index and raw [1:n) is
the stripped column. Coordinates are zero-based and header-inclusive;
insertion indices refer to the augmented column.

The label-renaming control keeps the original headers and the shared
opening unchanged. It also loses every key at E2. The two fresh
planted cases recover their exact generating settings uniquely by
the first seven panels. Their frozen inverses recover all 464 body
symbols in the four reserved panels. The plants use random input
and rejection sampling to keep the index in the header's observed
numeric range. They calibrate the format test and decoding rather
than language recovery.

The independent check explicitly constructs each augmented column,
stably sorts its row indices, and reproduces all 884,352 description
checks. It independently reconstructs the planted columns from
sorted rotations and verifies source and key hashes. The Eyes data
and their panel headers were previously exposed. A different index
encoding, untested order, combined-panel transform, or additional
coding layer remains open.
