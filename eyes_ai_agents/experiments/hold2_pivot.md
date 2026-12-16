# N2260. Class-free swaps after the spare

Common reset at raw 1. All nine previously exposed panels in corpus.json,
raw zero-based header-inclusive [1,end). 60 weak matches only. No holdout.
A read at p emits deck[p], exchanges deck[p] with deck[82], exchanges
active positions p and q, then rotates only the 82 active positions left
by s. There is no separate symbol, class, exception or additional shuffle.
Changing the rotation sign just renumbers s. Two-layer equivalent:
read inner[p] as outer index, exchange that outer card with the hidden
card, then swap inner[p],inner[q] and rotate inner. Name inner cards by
their outer occupants just after raw 1. The ciphertext identifies their
subsequent read sequence via hold_class.tokens.

## Previous scope

N2252 and N2254 report stronger shifted Cluster-1 matches, including
long uninterrupted regions. N2254 explicitly requires W1[59]=E2[69]
at H6 entry in its convention. This is absent even from transitive weak
closure. N2253 requires full shifted peeled maps, not just repeated
columns. The N2254 all-X slice has four strides and 32 B82 choices, not
a weak-policy exclusion for the class-free operation. Reports inspected;
historical engine scripts not found here. Their negative results are not
used as premises. N2259 is about rotation alone, not these swaps.

## q = X fixed

After being read, the inner card goes to X, then moves left s. Until the
earlier of its next read and its return to X, it cannot move any other
way. A consecutive return gap g <= L = 82/gcd(82,s) pins the next
input to X-g*s mod 82, including equality at g=L. For 80 strides L is
41 or 82. The weak tie W1[44]=W1[74] requires equal positions after
return gaps 12 and 27 (previous visits 32 and 47). This requires
15*s=0 mod 82, impossible. Even without ties, observed short gaps force
at least 40 distinct positions for L=41 and 79 for L=82.

For s=0 or 41 work in nonrotating coordinates from raw 2. The pivot
occupies one fixed slot or alternates between two. Enumerate their
initial occupants (82 or 6642 possibilities). After each inner read
exchange the selected token and the current pivot occupant. For s=0
E2[39] and E2[74] never read the same physical position. For s=41 the
weak pairs (39,74) and (49,84) in E2 must both select opposite physical
positions. No assignment admits a consistent opposite partner map.
A second implementation uses physical arrays to check these cases.
No alphabet cap is needed. This excludes every X,s for this update.

## q = p+D mod 82

D=0 reduces to rotation alone. E4 raw 68 and 90 read the same token
but their weak W4 partners read different ones at the same time offset.
For s=0 all reached slots lie in H union H+D, so K>=41. For D=41
and s=41 the same support bound applies. Otherwise for D=41 and s
nonzero mod 41 the inner card moves only by -s modulo 41. In units
of s, a weak match at i,j forces the initial residue difference j-i.
One component of 20 tokens forces all 41 input residues on the full
trace. See hold2_offset.json for a read for each. Thus K>=41.

At K<=37 this leaves 80 offsets times 81 strides unclassified by these
checks. Multiplication by units modulo 82 normalizes s to 1 or 2 (80
offsets each), or fixes 41 with offsets normalizable to 1 or 2. This
uses arbitrary, relabelable input positions. No feasibility implied.

Run hold2_pivot.py then hold2_offset.py. Each uses 82 generated keys,
one per stride, testing the requisite trace or modular identities. JSON
outputs include corpus, source and key hashes. Not blind recovery.
