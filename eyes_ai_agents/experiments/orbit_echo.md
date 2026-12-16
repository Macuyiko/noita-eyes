# N2160. The final read closes the ten remaining stable splits

Raw zero based E2 starts 45,80 and W1 starts 40,70. Common root at 0
or 1. Three input-selected permutations each reflect both rings. The
rings are the two position orbits. Assume each of the nine columns
0,1,2,4,5,7,8,10,11 has one common input across the four copies.
These are conditional ties implied by the weak policy. No other ties,
no language, no guard and no predetermined head count are needed.
All data exposed.

    column  0  1  2  .  4  5  .  7  8  . 10 11
    E2 45   6 13 64    49 64     6 49    13 16
    E2 80  41 72 57    23 57    41 23    72 42
    W1 40  47 44 48    19 48    47 19    44 26
    W1 70  68 46 17    13 17    68 13    46 67

For completeness the N2157 argument only needs these columns.
The repeated read at 2 and 5 forces all offset-3 reflections to agree
on the ring of column 2. They must differ between the first and fourth
copies on the ring of columns 1 and 4 (connected by 13), else the odd
relative reflection maps 49 to 13 and 13 to 46, impossible. Call those
rings C and B respectively. The readings at 4 and 8 force agreement
at 6 on B. Then 0 and 7 cannot belong to B, since their return would
cross just one differing update on B. Thus they lie on C. At most two
different reflection constants act on C, since two of the three rows
coincide there. All three cannot coincide there since a single
reflection has orbits of size at most two.

N2158 gives equal directed spacings for columns (0,2) and exactly
two spacings for (1,4), with first and last different. The reduction
to 19 cards drops its additional membership constraints for 5,10,62
and all other labels outside the table.

## The new test

The last column belongs to one ring. If B, use the read at 10.
Its update and both heads are shared, so the four directed distances
must be equal. If C, use the read at 7. Only the update at 9 may vary
between 7 and 11. That leaves at most two directed distances on C.
Explicitly, reverse the direction for odd starts because every update
flips the orientation. Changing header convention negates all distances
and preserves equality. The earlier label is also read at 1 or 0
respectively, so the two tests are

    B  16 -> 13, 72 -> 42, 44 -> 26, 46 -> 67    one value
    C  16 ->  6, 41 -> 42, 47 -> 26, 68 -> 67    at most two

This uses the end of the echo rather than its earlier occurrence at -6.

## Computation and controls

For each master order choose any subset for C and retain the complement
for B. Each circle inherits the relative order of its labels, up to
independent rotation and reversal. The unanchored 64 labels affect ranks
and are freely placed on either ring subject to the master order.
orbit_echo.py counted arcs directly on the ten N2158 survivors with the
older membership constraints. Both alternatives failed for all ten.
orbit_echo_check.py independently counts earlier labels on each ring
to form ranks, using corpus-derived columns, and checks every N934
glyph order and modular stride without the shortlist or extra ties.

All 5760 glyph and 82 stride cases (two ring assignments per order)
were infeasible. Ten seconds per case, four workers, no unknowns.
An initial rank implementation rejected a positive control and was
discarded. Recomputing each prefix sum independently fixed that error.
The final run accepts ten random interleavings apiece of the N2157
opening key and a new 92-read physical key with column 11 on C.
Both are sparse fits. The latter was found in 11.6 seconds with eight
workers and a 90-second cap. Direct replay checks all 60 ties.

Run uv.exe run --no-project --with ortools python -B experiments/orbit_echo_check.py.
The stored extra control is orbit_echo_plant.json. Its generator uses
orbit_joint.py with the linked component containing 16 assigned to C.
Hashes, control identifiers and counts are in orbit_echo_check.json.
The excluded master orders are precisely the N2158 finite families.
Separate unrelated orders for the two rings and other masters remain open.
