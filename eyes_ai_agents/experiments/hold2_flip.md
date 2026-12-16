# N2261. Opposite-position swaps require at least 56 input positions

N2260 raw 1 common reset, all nine exposed panels, zero-based
header-inclusive [1,end), 60 weak matches. After exchanging the read
with the hidden card swap p with p+41 mod 82 and rotate left by s.
No language, head layout, or further plaintext assumptions.

If s=0 or 41, the inner card never leaves its opposite pair. A chain of
weak ties linking three distinct inner cards therefore excludes both
strides at any K (W1[41] ties E2[46] and W1[71], tokens 44,49,46).
Otherwise divide coordinates modulo 41 by s. In the 20-token N2260
component a tied pair at i,j fixes the difference of scaled starting
residues to j-i. There is one common arbitrary offset. Subtracting i
from each scaled coordinate gives all 41 residues over the full traces.

## A direct K=41 contradiction

The weak-tie path 2,23,44,49,72,56,37,6,47 has time differences
35,-10,5,35,-3,35,-10,-5 summing to 82. Therefore tokens 2 and 47
are opposite. Starting immediately after raw 1, W2 reads neither before
reading 47 at 20. E5 reads 2 at 6 and then 47 at 20, with no other
intervening read of that pair. Each visit flips the pair and both panels
have the same clock. The two reads of 47 at 20 require opposite input
positions, hence one residue needs two inputs.

## Stronger bound

A position modulo 82 is determined by its residue modulo 41 and parity.
Assign each of the 20 tokens a distinct opposite partner. A known second
token at the same residue fixes that partner. For each read the required
input parity is the XOR of starting parity, prior visits to either partner
since raw 2 in the panel, and (i-2)*s mod 2. Require tied inputs to agree.
Minimize the number of scaled residues at which both parities occur.
CP-SAT with eight workers and 30 seconds per parity proved optimum 15
in both relaxations, hence K >= 41+15. Remaining tokens are not globally
placed and extra reads can raise the bound. Four planted 46-head physical
keys at strides 1,2,27,54 check the parity model with known partners and
starting parities. Run hold2_flip.py with ortools. Hashes in hold2_flip.json.

Separately, at s=0 with any D and K<=41, all 82 inner tokens being read
requires H and H+D disjoint and covering all slots. Every swap is then
within a fixed pair. The same three-token argument excludes this case.
These results do not impose K>=56 on other nonzero rotation/offset pairs.
