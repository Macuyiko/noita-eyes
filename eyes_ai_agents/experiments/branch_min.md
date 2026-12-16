# N2221. Ten exceptions are necessary and sufficient on all nine bodies

All nine panels exposed, raw zero-based [1,end), 1027 symbols. Exclude raw 0 as a header. A common starting deck, fixed injective input slots, read then apply a fixed slot permutation determined by that input, emitted card sent outside the readable set on every possible input. Pick any permutation A. Charge one for each actual use of a move other than A. No restriction on the number of different moves. No plaintext equality assumptions in the main result. This extends the N1393 deadlines and N2116 singleton lower bound. It does not show that one special input suffices.

## Short proof

For every pair there is a t with the same label read at t in one panel and t+1 in the other (see due in branch_check.json). Identical shuffle histories through t would put that card in the same slot after update t, both unreadable and readable. Hence at most one panel can be entirely ordinary. At least eight panels pay at least once.

E1[7] and E3[8] are both 29. At least one of these panels has paid by update 7. E1 belongs to a trio with W1 and E2 with identical body output through 7. E3 belongs to a quartet with E4, W4 and E5 with identical body output through 7. The shared reset and deterministic decoding imply the entire paying group made identical moves through 7. All but at most one in that group must pay again or two histories never diverge. This adds at least two to the initial eight.

If the N2220 sixteen input ties are imposed, the trio shares the same entry at raw 25 by its literal opening and must pay at least four from then on. If the trio paid by 7, add three early uses and at least five for the other six panels. If the quartet paid by 7, add four early uses plus three further quartet uses and at least one across W2 and W3. Either way at least twelve. This is a lower bound only. N2220 also gives at least fourteen if the ties hold and W1[60,64) has no exception.

## An attaining construction

The ordinary permutation cycles slots 0..24 and 25..82 independently, advancing one step on each. There are 29 ordinary and eight special input slots. All 37 occur. Each special slot uses its own permutation. A global permutation of ciphertext label names can be absorbed in the deck.

| Panel | Exceptional raw indices |
|---|---|
| E1, W1 | 3, 25 |
| E2 | 3 |
| W2, W3 | 6 |
| E3 | 10 |
| E4, E5 | 21 |
| W4 | none |

Choose the branch dates above. The ordinary continuation at the root follows W4. The branch at 3 follows E2, with two more departures at 25. For each branch assign cards bijectively to starting slots, correcting for the number of ordinary steps. Every ordinary read requires an ordinary slot, departing reads require distinct special slots, and the card that opened the branch must be unreadable at the new entry. Bipartite matching solves these placements on a candidate layout. Joining a before and after deck specifies one full permutation for each special input. There is only one entry transition to realize per special input, reused identically at the shared raw 3.

Search used up to 60 starts of 10000 proposed layout swaps, including skips, stopping on success. Candidate charts are saved in branch_min.txt. branch_check.json stores the key, SHA256, exact tapes, raw event dates and pair deadlines. The key deck is slot to label. actions maps a readable slot to the permutation taking old positions to new positions. The independent replay tracks each label and separately encodes each tape. All 37 squared possible adjacent input pairs avoid doubles. Only two of the sixteen N2220 hypothesized equalities hold.

## What this leaves undetermined

Seven special inputs occur only once each. Compose each such move with a rotation of the readable slots among themselves and of all unreadable slots among themselves. This preserves the guard and has no fixed point. With the same root, same ordinary move and same input tapes, every output after those departures changes. Subsequent ordinary moves preserve the mismatch. Exactly 677 body cells change jointly. The remaining 350 stay fixed in this construction. The alternative outputs are synthetic and are not a second fit to the original data. This demonstrates flexibility after fitting the prefixes, not individual ambiguity conditional on all other cells.

Ten suffix permutations retaining the prefix through each panel's branch, within-panel histogram and absence of doubles gave no fit at the same search budget. Four generated targets with the known key and altered ordinary input tails also produced no blind fit. All four replay with the planted key. Consequently heuristic failures are inconclusive. The controls need not preserve internal repeats and support no significance claim.

## Audit

Run python -B experiments/branch_audit.py to check the saved actual and alternative keys and planted replays. For a fresh search build branch_min.cpp with g++ -O3 -march=native -fopenmp -static into tmp/branch_min.exe, then run branch_min.py, branch_check.py and branch_audit.py in order in experiments. Parallel search can find another key. Preserve the files for the reported instance when rerunning. The fitted layouts and measured tie counts apply only to this instance. This is not a language identification or a decryption.
