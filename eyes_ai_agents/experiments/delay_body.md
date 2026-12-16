# N2230. How late can a shuffle choice affect the readable cards?

Full nine bodies raw [1,end), zero-based with header 0. No plaintext alignment, alphabet order, space hypothesis or language. Exposed fit. A common starting deck and deterministic reset. Each input reads a distinct slot in H, then a permutation sends the emitted card outside H for every possible input. The permutation may depend on the input history. The results here concern the effect of the permutation on the cards available at the next read, regardless of which input is actually chosen.

## Bound

Suppose all moves p have the same predecessor R(h) = inverse(p)(h) for every readable slot h. Then the next readable cards do not depend on which move is used. R(H) is disjoint from H because every slot in H can be emitted and its own move must send it outside H. In particular every move sends every readable card outside H.

The stronger requirement that two successive updates also always bring the same cards to H is impossible. W1 and E2 decode identically up to raw 25 from the common reset. If two steps were invisible, before raw 27 both would have 52 at the same readable slot since E2 reads it there. No move could put that card in H for W1 at 28. But W1[28] is 52. This excludes every move family agreeing on inverse images of H and of R(H), independent of the number of moves.

With just the first layer common, W1 and E2 must choose different moves at raw 25. More generally if two panels first differ at t, and a card appears at j and j+1 respectively, they need a move difference in [t,j-1). If the card is read by either panel at t+1, the common first layer already puts it at the same slot in both before that read. Now a difference is required in [t+1,j-1). Otherwise the card remains aligned up to the move immediately preceding j, and that move brings it to the same readable slot in both, contradicting the second read.

For W2 and E3 the first difference is at 6. E3[7], W2[11] and E3[12] are all 60. Thus [7,10) must contain a different move. This means positions 7 through 9 inclusive. A difference at 10 would be too late because the card would be in the same readable slot at 11.

For a singleton trigger with just two moves determined by the current input, exactly one of W1[25] and E2[25] must be the trigger. At 25 the three panels share a deck, and E1 emits 80 while W1 emits 29 and E2 emits 69. Therefore E1 cannot also trigger. In particular, a shared space at 24 followed by a nonspace at 25 in both W1 and E2 contradicts this type of delayed shuffle. The rest of the replacement template is unnecessary for that deduction.

## Physical construction

The smaller saved key uses 37 slots and one ordinary move consisting of cycles of lengths 34 and 49. Eleven ordered pairs of consecutive inputs select special permutations, all other pairs use the ordinary move. There are 13 uses in total. The first input uses the ordinary move. Each special permutation has exactly the same inverse images of H as the ordinary one. All 1027 cells decrypt and re-encrypt, all 37 slots occur and the guard holds. The different moves in E2 and W1 at 25 have different two-step sources at 36 of the 37 slots. This attains the timing bound for controllers allowed to remember the previous input. The same result for a fixed permutation per current input remains open. Ten uses are a lower bound from N2221 since the decision is deterministic on identical prefixes. Thirteen is an upper bound.

Construct a tree of virtual decks advancing by the ordinary permutation. Make a separate deck at each designated special move. At the handover, all readable slots on the two charts must contain identical labels. Filter label domains across these links and check within-chart matching. Use SAT to assign labels to slots with exactly one of each per chart. If two appearances of a bigram require different moves, add a clause excluding those four read-slot choices and resolve. Each completed handover determines the entire special permutation. This fits many free parameters. No plaintext or authorship claim follows.

Heuristic runs with special moves attached solely to individual input slots did not produce keys with the tested schedules. The original timing from N2221 has W2 departing at 6, E3 at 10 and ordinary steps in between, which violates the sharper constraint on 60. Changing W2 to 7 and permitting bigrams led first to a 19-use key. A reduction search allowed unused splits, 32 starts of at most 6500 proposals with eight workers, and produced the 13-use key. SAT was capped at 300000 conflicts per call and 100 bigram repairs. Additional ten and eleven use layout searches failed to obtain verified keys. All failures and caps are inconclusive outside the stated timing deductions.

## Reproduction

Run python -B experiments/delay_audit.py. It independently reconstructs input tapes from the keys (delay_reduce.json and delay_solve.json) and replays using inverse deck coordinates. All 79 cross-panel deadline instances pass. For 32 seeded generated keys preserving opening prefix ties, 2369 deadline instances pass including 64 where the card is already aligned at t+1. These are consistency checks only. See delay_audit.json for the raw coordinates, exact input and key hashes, tapes and deadlines.

To reconstruct the smaller key from the saved layout copy experiments/delay_reduce.txt to tmp/delay_reduce.txt and run uv run --no-project --with python-sat python -B experiments/delay_solve.py. The new key goes to tmp/delay_candidate.json. For new layouts compile delay_reduce.cpp with g++ -O3 -march=native -fopenmp -static and supply delay_fit.build(delay_fit.D) on standard input. Parallel search can produce different layouts.
