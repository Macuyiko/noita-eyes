# N2251. Partial clock from 20 physical slots

N2247 two shifts a,b, d=b-a modulo 82, common reset at raw 1. Coordinates
are zero-based header-inclusive [start,end). Full corpus previously exposed.
No prediction or scoring. Assume the 60 weak matches, use their N2248
consequences. No stutter ties. This is a necessary projection, dropping the
37-position cap and most incidental head-class constraints. All counts below
are unweighted grid sizes, not probabilities or independent replications.

## A class decision and an input decision

Let F_i be phase E2[i+5] minus W1[i]. Columns 31 and 38 have the same
ordered token pair and tied inputs, so F31=F38. The tied steps imply
F32=F39=F38 and F30=F31. Write j=bit(E2[44])-bit(W1[39]).
Then F40=F32+d*j. Column 44 is tied with F44=F40 and uses exactly the
same ordered slots (0,2) as column 32. Hence

    input(W1[32]) == input(E2[37]) iff j == 0.

Likewise k=bit(W4[99])-bit(E4[96]) measures the change from West column
95 to 98. Columns 71 and 98 share (56,72), and 71 has the phase difference
of 95. Thus input(E4[71]) == input(W4[74]) iff k == 0.
Neither queried equality was assumed. Neither is unconditional.

## Projection

x,y count second shifts on W1[40,70), E2[45,80). The shared 12-bit
word allows x-y <= 18, y-x <= 23. Let z be the count on E2[1,45)
minus W1[1,40). Since both starts agree up to raw 25 and F30=F39 by
count balance (N2248), -5 <= z-j <= 10. Set

    U=30a+dx, V=35a+dy, F=5a+dz, A={0,F,U,F+V} mod 82.

Order the four reads as W1[i], E2[i+5], W1[i+30], E2[i+40].
Each tied column in the common window places a translate of A.
Fix slot 47 at zero. Columns 40 and 51 overlap at token 6. Columns
44 and 41 overlap at 44. Let P=X62, R=X0 where X is the slot position.
The three sets below must have cardinalities 7,7,6 respectively.

    A union (A+F-U)
    A union (A+U)
    A union {3F-U+V, V+d*j}

The last set is relative to P. The last two offsets come from tokens 34
and 21 using West 69/70 and column 30. West 98 implies
R=-P-2U-V+d*k. Its gap changes back by West 100, so nonzero k forbids
equal heads at West 99. Enumerate j,k in {-1,0,1}, try P=0..81 until
a placement succeeds, reject any collision across all 20 coordinates.
On this grid the three cardinality tests and count limits alone give
exactly the same signed masks as that search. This equivalence is
empirical over the specified finite grid. No general extension theorem.

## Results and checks

83 pairs times 17280 triples. 1045721 of 1434240 remain, 9482 to 14577
per pair. The individual domains retain 30-31 of 31 x, 35-36 of 36 y,
16-18 of 18 z. Conditional on the triple and pair, 10680 require j=0,
140077 forbid it, and 894964 allow both cases. Every surviving j permits
every k in this projection. Example (32,34), (15,16,1) gives U=6, V=4,
F=80. V+d=U and V-d=F+V, forcing j=0. No evidence selects this triple.

Compile hold2_clock.c with Zig cc -O3 to tmp/hold2_clock.exe. Run
hold2_clock.py, node experiments/hold2_clock_charts.cjs from repo root,
then hold2_clock_audit.py. Binary records use two bytes per grid entry,
little-endian low nine flags in (j,k) order followed by the last passing
case's P. The audit checks masks with the three direct tests and rebuilds
a placement for each surviving triple. A West 99 offset error in development
was corrected and the grid rerun. 83 generated decks check physical
tracking and balanced-return logic, not full key recovery. The independent
chart reader checks both equivalences and masks on 325536 N2249 partial
layouts. Of these 69810 assign incompatible bits at 32/37 despite equal
heads. This is a diagnostic on the sampled clocks only, not additional
word exclusions. Input, source and control hashes in hold2_clock_audit.json,
chart hashes in hold2_clock_charts.json.
