# N2223. Eleven exceptional reads are necessary and sufficient for all 60 weak matches

Full nine bodies from raw 1 to end. Zero-based header-inclusive coordinates. All data exposed. Common deck, fixed distinct readable slots, read then apply the permutation assigned to the input. Every emitted card must land outside the whole readable set. Pick an ordinary permutation A and count actual uses of all other permutations. No restriction on how many other permutations exist. In the five N2116 windows H1, H3, H5, W1S and H6, assume equal inputs only at offsets where the ordered ciphertext pair occurs more than once in that window. These are 60 hypotheses. No language, order of labels or plaintext established.

## Lower bound from two of the matches

The same-label cross-panel deadlines in N2221 require all pairs of shuffle histories to diverge. At least eight exceptional uses must occur outside the three tails W1, E1, E2 starting at 25. Indeed E1[7] = E3[8] forces a nonordinary move by 7 in the first trio or in the E3/E4/W4/E5 quartet. If the trio pays, all three pay identically and at least five of the other six must pay. If the quartet pays, four pay identically, three have to pay again, and W2 or W3 pays as well. The trio has identical decks before raw 25 by deterministic decoding of their common opening.

Suppose only two exceptional uses remain in those three tails.

1. W1[59] and W1[89] have tied inputs. Their cards return after 9 and 10 steps, respectively, at 68 and 99. The slots just after 59 and 89 coincide. Nine ordinary moves in both copies would leave one card unreadable just after 68 and the other readable at 99. W1 therefore needs an exception in [60,69) or [90,99).
2. W1 and E2 must split by 27 because E2[27] equals W1[28]. If W1 used both exceptions, E1 and E2 would never split. Thus E2 pays at 25, 26 or 27, E1 never pays after 24, and W1 pays once by 66 because E1[66] equals W1[67]. Its only possible dates are 60 through 66.
3. At 42 the decks in E1 and W1 are still identical, and both read 48. The proposed tie W1[42] to E2[47] therefore puts E1[42] and E2[47] at the same slot. E1 reads 48 again at 98 after 56 steps. E2 reads 64 again at 102 after 55 steps. After 56 ordinary moves a slot must be both readable and unreadable. Impossible.

This proof works for arbitrary cycle decompositions and alphabet sizes. As a secondary check branch_phase represents each label in an uninterrupted segment by its slot adjusted backwards for elapsed ordinary steps. Tied reads impose relative offsets. Every one of the 21 dates has a component without any legal orbit length from 1 to 83 under all 60 ties. The test retains 24 generated guarded examples with the same tied positions and timing under known moves.

## Construction

The key in branch_proof.json uses 37 input slots. Its ordinary shuffle cycles 0 through 3 and 4 through 82 separately. Nine specialized permutations implement nine departures. E1, W1 and E2 share a departure at raw 3. Individual departures are E1 at 25, W1 at 63, E2 at 26, W2 and W3 at 6, E3 at 12, E4 and E5 at 21. W4 stays ordinary. All 1027 reads and 60 matches replay, and the guard holds for every possible following input. The W1 date is a fitted choice.

The search split each card trajectory at the proposed departures. Relative offsets from equal inputs join card positions into groups. Search at most 200 starts of 25000 layouts each, over 36 candidate schedules. Assign groups to cycle positions, match remaining cards to slots and complete each branch's deck. The before and after decks specify that departure's permutation. Success is independently verified. Search failures have no force. These specialized moves contain substantial fitted information.

## Why extending the alignments matters

Only one of 94 additional offsets agrees in this key, E4[88] with W4[91]. These are exposed observations, not held-out predictions. In fact add the four W1 self-matches at 35..38 with 65..68, four at 60..63 with 90..93, and two W1/E2 matches at 32..33 with 37..38. Then at least twelve exceptional uses are needed. Attainment of twelve is open.

With at most three uses in the trio tails enumerate one W1/E2 split by 27, the W1 occurrence from step 1, and any remaining single use. Require all pair deadlines, equal ordinary/exceptional flags on tied inputs, and the analogous 14/15 return inequality from W1[54] and [84]. Step 3 requires a W1 exception before 42, an E1 exception before 98 or an E2 exception in [47,103). These necessary tests with the original 60 leave 7767 placements. The ten additional matches force W1[34,39) and [64,69) to agree in inputs. By N2220 the products in [30,34) and [60,64) must differ. All 7767 fail either the extra equal flags or this product test. No assumption that two exceptional moves are identical unless their inputs are tied. This does not establish a minimum number of additional ties in the real cipher.

## Audit

Run python -B experiments/branch_verify.py in the repository root to verify the saved key, dates, matched positions, guard, lower-bound checks and generated controls. Tapes use index raw minus one. The deck lists card by slot and actions list destination by old slot. branch_verify.json stores hashes and results. To reconstruct from scratch run branch_eleven.py, compile branch_eleven.cpp with g++ -O3 -march=native -fopenmp -static and supply branch_eleven.in on standard input from the repository root. After a successful search branch_proof.py converts tmp/branch_eleven_best.txt into a key. Preserve the recorded instance when replicating. Parallel searches can give different keys.
