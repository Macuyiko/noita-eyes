# N2248. What the weak matches force in the two-class schedule

N2247 model, arbitrary common reset at raw 1. All nine exposed panels,
raw zero-based header-inclusive half-open indices. No evaluation split or
prediction claim. All 60 weak occurrences assumed equal inputs. No other
plaintext assumptions except in the separately labeled reunion scenario.
The 37-position constraint and most deck and input consistency conditions
are deliberately relaxed. Counts below are exact for the listed tests,
upper bounds for the cipher. No independence or probabilistic interpretation.

Name the 82 physical slots by their occupants after raw 1, as in N2247.
Let the shifts be a and a+d and let B be 0 or 1. For a pair of stretches
at fixed offset the phase difference changes by d times the difference
of B bits. In counts of ones work modulo n = 82/gcd(82,d), one of 82,41,2.
When inputs are tied, the corresponding ordered slot pair has signed
position difference equal to the phase difference. If the same ordered
pair recurs at another tied column, the intervening counts match modulo n.
These implications need neither identical intervening letters nor their
order. Matching slots at matching phases imply matching inputs and bits.

## Four copies

Use W1 index i as the reference for W1[i], E2[i+5], W1[i+30], E2[i+40].
In [40,52) nine columns are tied across all four copies. The same ordered
four slots occur at 45 and 48. Only column 46 is untied in [45,48),
so its four bits must match. In [41,47) the repeated endpoint tuple now
forces 43, and in [42,50) it forces 49. Thus 21 binary choices reduce to
12. Column 43 uses exactly the tuple of 45 and the phase differences
stay unchanged from 43 to 45. Therefore the four inputs at 43 must also
agree. This argument makes no assertion of input equality at 46 or 49.
For each normalized shift pair a further necessary test enumerates
all 4096 words, requiring identical bits whenever a slot recurs at the
same phase. For 59 pairs all pass. For the other 25 between 2280 and
4032 pass. This last pair-specific screen is separate from totals below.

## Other count checks

The W1[31] to E2[36] and W1[38] to E2[43] slot pairs coincide.
After subtracting tied columns 31 and 34 this compares five bits on
each side. Their totals match, modulo n. There are 252 of 1024 choices
for ordinary gaps and 512 for the half turn.

Compare E4[i] to W4[i+3]. The relative phase at 68, 69, 70, 86, 95
and 100 must agree by repeated pairs and tied steps. It must differ
at 90 since E4 uses the same slot as at 68 while W4 does not. Thus
[87,90) and [91,94) have nonzero, opposite count differences modulo n.
For n=41 or 82 this means unequal counts followed by exact compensation.
For n=2 both differences are odd. The six columns allow 524 or 1024
of 4096 paired bit assignments. Additional balances arise in [70,86)
and [95,100). DP counts were checked against binomial sums.

## Stutters

E1/W1 [25,50) and E4/E5 [21,43) start at their first differences.
Track cumulative difference modulo n from zero. At each same-slot read
with zero difference impose equal bits. This is automatic. In the extra
scenario additionally require zero difference at all same-slot literal
reunions. The first pair then needs balanced four-step edits at [25,29)
and [33,37), 70 of 256 paired choices per edit (128 for the half turn).
The second pair has different slots at 39 despite both emitting 54.
Equal inputs at 38 force identical phases at 39, so 39 must differ.
Equal inputs at 39 would instead force phases different at 39 and 40,
so both 38 and 40 must differ. All literal cells tied is impossible.
With equal inputs at 38 and 40, 39 still uses the same class on both sides.

## Scope of counting

Merge identical prefixes, weak ties, then the three forced bit columns.
1027 variables become 918, 868 and 859 respectively. Count the H3 block
(53 variables), E4/E5 stutter (44), E1/W1 stutter with the extra H5 bits
(55) jointly within each block. Union-find verifies disjointness. The
other 707 bits are free here. Log2 counts for the automatic and extra
scenarios are 846.98 and 811.32 (half turn 836.48 and 819).
Projecting onto W1,E2,E4,W4 gives 351 merged variables and log2 counts
341.96 or 346 for the half turn, in either scenario. Every such partial
schedule extends in this relaxation by copying W1 to E1 and E4 to E5
over the stutters. Those 47 new bits are otherwise free. This does not
prove that any complete deck can realize the resulting schedules.

Run python -B experiments/hold2_sched.py then python -B experiments/hold2_joint.py.
JSON outputs include input and implementation hashes. Thirty generated
four-copy examples check physical token tracking and constant displacement
on equal words, not recovery. The three unknown bit differences were
also checked by enumerating all 27 signed assignments per modulus.
All real checks are retrospective. See hold2.md for exact solver limits.
