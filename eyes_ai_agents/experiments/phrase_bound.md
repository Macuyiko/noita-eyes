# N2220. Why the four positions between W1 copies matter

All previously exposed. No forecast or language claim. Raw zero-based [25,end) in W1, E1 and E2. Each input reads a fixed slot then applies its fixed permutation of slots. Every emitted card must land outside the entire readable set. This guard is stronger than observing no consecutive equal outputs. Choose any permutation A as ordinary. Count one exception per actual application of any other permutation, regardless of how many choices there are. No restriction on the first 24 steps.

## A four-step inequality inside W1

Assume only W1[34,39) and W1[64,69) have equal inputs. Then the net slot permutations on W1[30,34) and W1[60,64) must differ.

W1 reads 21 at 30 and 38, and 64 at 59 and 68. Immediately before 38 and 68 these cards occupy the same slot in their respective states by the assumed last input. Undo the four common moves immediately preceding those reads. The two tracked cards must therefore be in corresponding slots before 34 and 64. If the preceding four-step products were equal too, undoing them would put the cards in the same slot before 30 and 60. At 30 the slot is readable. At 60 it contains the card just emitted at 59, so it must be unreadable. Contradiction. No common reset is used.

A second inequality follows from just the input tie at W1[59] and W1[89]. The cards emitted there return after 9 and 10 steps, respectively (64 at 68 and 62 at 99). Immediately after 59 and 89 they are in corresponding slots. The products on [60,69) and [90,99) must differ. Otherwise the landing just after the return at 68 is readable at 99. This is the N2112 argument without its other field and trigger restrictions.

## Six clauses

Only the following 16 pairwise input equalities from N2219 are used. They are hypotheses, including the intervening positions.

* W1[30,34) equals E1[30,34) and E2[35,39).
* W1[34,39) equals W1[64,69), and W1[59] equals W1[89].
* E1[42] equals E2[47], and E1[45] equals E2[50].

Each row requires at least one non-A move across the indicated union of cells. Positions are actual reads. A tied input using a non-A move counts at each occurrence.

| Entry condition | Required union | Reason if all ordinary |
|---|---|---|
| independent | W1[30,34) or W1[60,64) | first inequality |
| independent | W1[60,69) or W1[90,99) | second inequality |
| independent | E1[45,98) or E2[50,103) | tied first reads, then 48 returns at E1[98] after 53 steps, 64 at E2[102] after 52. After 53 ordinary steps one slot is readable, the other forbidden |
| common at 25 | W1[25,28) or E2[25,28) | 52 read at E2[27] would land at W1[28]'s readable slot |
| common at 25 | W1[25,33) or E1[25,33) | tied 33 would emit the same label, yet 25 differs from 40 |
| common at 25 | E1[25,42) or E2[25,47) | 48 goes from E2[29] to E1[42] in 13 ordinary steps in the common frame. 64 goes from E2[33] to E2[47] in 14. Tied final slots imply the landing after E2[33] is the read slot at E2[29] |

The three common-entry rows cannot be covered by one actual read. If W1[60,64) is all ordinary, a non-A move in W1[30,34) costs three uses by the first line of ties. The second and third independent clauses each require a further use disjoint from those three. With shared entry the fourth row adds one more.

| Exact number of non-A uses in W1[60,64) | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Independent entries, lower bound | 5 | 2 | 3 | 4 | 5 |
| Shared entry at 25, lower bound | 6 | 4 | 5 | 6 | 7 |

Consequently at four uses with common entry the gap carries exactly one, at five it carries one or two. The table gives exact minima of the clause cover only. No attainment claim for physical decks. Density and actual card order are unknown.

## Reproduction and checks

phrase_bound.py verifies endpoints and the 16 ties against the N2219 core and computes a dynamic program over covered rows and gap count. The proof above is independent of the exploratory search.

phrase_gap.cpp and phrase_gap.py implement an additional relaxation on the entire return-only template. Track equal slots for the same token and common starting positions for each label. Propagate both ways through A. Drop transition constraints at every non-A step, even between copies, so differing moves need not agree. Retain the landing guard where requested. Shrink contradictions to clauses and choose a minimum-weight set hitting them. Here a pass only means this relaxation found no contradiction. With common entry at 25 first passes cost four unrestricted, six avoiding the gap. Without the guard both pass at two. This latter result does not establish feasibility without the guard. All 8028 previous raw1 candidates pass the relaxation and 24 guarded generated examples retain their planted classifications.

Compile phrase_gap.cpp with g++ -O3 -march=native -static into tmp/phrase_gap.exe and run python -B experiments/phrase_bound.py. The JSON stores input and code digests, the ties, minimum covers, and exploratory clauses indexed by the N2219 core. No fitted target key.
