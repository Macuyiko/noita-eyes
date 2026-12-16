# N2145. One extra West mismatch needs prolonged separation

Same raw zero-based alignment as N2144. E5[33:99) against W4[34:67)
then W4[68:101). Allow one different input at any aligned index t from
0 to 65, plus the W4[67] insertion. Common arbitrary circle of 83, any
initial origins and previous cards. Read one of 82 indices after hiding
the previous output. Turn by the input after the read. All data exposed.

In each uninterrupted run of equal inputs, the right origin minus the
left is constant. The right minus left rank displacement is that constant
plus a skip error of -1, 0 or +1. Once zero it stays zero. Delay here
counts initial nonzero errors, including a whole run if it never locks.
The three possible runs start at entry, after the insertion and after
the mismatch. A short run can end without locking.

## Any turn sizes, delay at most two

Discard the first two cells of each run and the mismatch. The labels are
graph vertices. Each observed pair imposes rank(y)-rank(x) equal to
D + s [i>=33] + u [i>t] modulo 83 for arbitrary D,s,u. Propagate these
three formal coefficients along a spanning tree per connected component.
For 64 placements two distinct vertices have identical coefficients.
For t=38,39 a cycle forces u=0 (also visible from repeated 9 to 63
at 36,54). Two vertices then coincide. This covers any three translations.
Run clip_delay_two.py for this shorter proof.

## Turns 0, +/-1, +/-16 and delay at most seven

clip_delay.py adds skip errors to those equations. D is 0..41 by
reflection (negate ranks and turns, origin maps to -origin-82, h to 81-h).
The insertion s is a turn and u is a difference of turns. First discard
up to seven initial reads in each run for a necessary phase screen.
Then enumerate nonzero sign prefixes through length seven, with no pair
crossing the lock. A double flip would repeat the first label at lag two.
A flip moves the first label rank by the preceding sign. Three equal
nonzero signs require the first rank step to be a nonzero turn, since
the first two reads must both have turn h+1 (N2141). Enforce these
last rank tests only inside connected components. Cycle sums must vanish
and all within-component ranks must differ. These are necessary tests.

The 23 remaining shapes all have D=40, s=16, u=0. Only t=12 or 56
survives (E5 raw 45 or 89). Both have errors 0,+1,+1 at 32,33,34.
Write R for rank(34). Every shape puts rank(21)=R-17 and rank(20)=R+41.
At 33 the left physical offset is h and the right h+1. The next sign
persists, so h is 0,15,66 or 81. West's newly hidden 21 must be skipped.
Its offset is h-17-56 = h+10 mod 83. Only h=81 makes this at most h.
East must therefore have the preceding 55 at offset 82, rank R+1.
At 32 the displacement is 40, putting 14 at R+41, occupied by 20.
Thus none of the shapes is physical.

Seven synthetic physical controls with known phase parameters pass the
projection, including runs with five and six initial nonzero errors.
Use uv.exe run --no-project --with numpy python -B experiments/clip_delay.py.
The JSON records hashes and shapes. This is a retrospective exclusion.
Longer separations, extra input differences and weaker ties remain open.
