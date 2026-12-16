# N2203–N2205. The middle panels and a two-card constraint

All coordinates raw zero-based header-inclusive, half-open. All data previously exposed, only data/corpus.json full. No new blind observations.

## N2203. A conditional check on the middle alignment

The N1314 windows W2[12,35), W3[17,40), E3[18,41) have identical equality patterns. Relative to their first ABA starts 21,26,27 the repeated pairs are (0,2) and (-3,10). In all nine panels the only ABA starts occur in these three panels. W3 also has 76 and 94. Each window has 21 distinct labels. A match of repetition patterns does not establish a common plaintext. In particular I found no selection-adjusted calculation for N1314's p<1e-9 in its cited RESULTS.md. The following measures something more specific.

Use the three A–B–A starts as anchors, trying all three W3 choices. Two donors propose a return wherever both have one at the same relative endpoints outside the three anchor cells. Allow lag at least three, with the pivot and both endpoints fitting within a span of 23. Make the same calls for each possible recipient. Of six calls three hit, all three are the SAME shared edge viewed from different sides. It predicts W2[31]=55 from [18], W3[36]=32 from [23], E3[37]=59 from [24]. Misses are W2[14] and W3[86], W3[104]. These are retrospective masked comparisons, not three independent predictions. The anchor choices, window length, and overlapping contexts were already known.

Conditional reference set. Keep the order of every other symbol and slide the first ABA as an intact triplet through each panel after the shared openings [0,6) for W2/W3 and [0,10) for E3. Preserve all label counts, no doubles, later ABA locations, and each panel's count of returns at every lag through the specified cutoff. Within this finite orbit, give each admissible combination equal weight and search all W3 choices identically. The stricter column also keeps each first ABA start in its observed floor(raw/26) bin.

| lag cutoff | any shared additional edge | any nested edge | identical 23-cell pattern with nested edge | same bin, 23-cell pattern |
|---|---|---|---|---|
| 2 | 1209/610624 | 254/610624 | 10/610624 | 5/12480 |
| 8 | 156/59472 | 33/59472 | 8/59472 | 5/2304 |
| 12 | 2/60 | 2/60 | 1/60 | 1/28 |
| 13 | 1/10 | 1/10 | 1/10 | 1/7 |

The overlap is unusual when the motif can move freely. The reference set shrinks drastically when longer returns are preserved. These ratios are not unconditional probabilities. They do not model author decisions, cover selection over historical alignments or account for all prior discovery choices. At cutoff 8 the additional literal agreement immediately after the ABA (W3[29]=E3[30]=81) occurs with the window in one placement. This detail was known in advance and is not an independent replication. A second enumeration by exact whole-window signatures confirms the two cutoff-8 window counts. A planted renamed pattern generates all three expected calls.

## N2204. Two matches tie 19 and 13 together

Assume only W3[26] ~ E3[27] and W1[44] ~ W1[74] in input. The first is a NEW hypothesis from the middle ABA. The second is among the usual 60. Both identify slots occupied by 19 and 13 with different time offsets, 1 and 30. Assume fixed injective reads on a common initial permutation. At each step let each card choose either shuffle independently, even within a single panel. No guard. For a time pair (t,u), the two candidate initial slots must reach a common slot at these times. Intersect both relations, rejecting equal initial slots. Reachability is necessary only.

With exactly three changed slots between the two permutations and no untouched cycles, use the N1918 contraction into 3362 layouts. This excludes 1134 raw0 and 1183 raw1, adding 1053/1098 to the earlier N2167 four-card loop. Unions are 1176/1225. Replacing the links with the later copies W3[28] ~ E3[29], W1[48] ~ W1[78] excludes 970/1032. Imposing all four gives the early result. Small oracle checks on 150 cases.

Even allow any number of rules and let each card leaving any common path enter any path. No untouched cycle. Of the 574 three-path length partitions, 155/164 fail, as do 102/109 of the 4109 four-path partitions. For two paths this is an 83-cycle with optional swap at fixed distance d. Only d=1,18,27,29 survive both frame tests individually. The earlier N2167 loop using four other links (E2[35] ~ W1[30], W4[93] ~ E4[90], W1[34] ~ W1[64], W4[87] ~ E4[84]) rules out 18,27,29 in both frames. Thus SIX proposed matches force d=1. This does not require the other 55 matches or even a deterministic switch rule.

## N2205. Why adjacent swaps require a run of 14

Swap positions 0 and 1 if selected, then rotate left one. A swap holds the front card in place and advances its partner two instead of one. Track displacement q from ordinary rotation until the four reads, all before tick 75. A card can pass the front at most once in this interval. If it skips the front its displacement is -1. Otherwise it can be held by a single consecutive swap run and has displacement between 0 and the maximum run L.

For a,b,c,d respectively the displacements at W3[26], E3[27], W1[44], W1[74], the root rank difference r(13)-r(19) equals both 1+a-b and 30+c-d mod 83. Hence a-b-c+d = 29 mod 83. For L<=13 the absolute value cannot exceed 28. For L=14 both a and d must be at least 13, b and c at most zero, and the rank difference 15 or 16. Thus the long runs must occur in W3 and W1 separately.

The bound is attained in both frames with deterministic flags per input, the usual 60 matches plus all 12 pairwise middle matches at offsets -3,0,2,10 across the three panels. Keys in aba_full.json replay every symbol with maximum run 14. They use all 83 inputs. They do NOT structurally prevent doubles. Width 37 without a run limit hit 60000 conflicts in each frame and is unresolved. The earlier N2201 exclusion with at most one possible double pair still applies under the 60 matches. These witnesses give neither a language nor a solution.

## Reproduction

Run uv run --no-project --with python-sat python -B experiments/NAME.py for aba_shift, aba_loop, aba_paths, aba_hold, aba_full and aba_audit. The hold diagnostic caps only tied prefixes, the full run caps entire panels. JSON alongside scripts stores hashes, seeds where relevant, and replay keys. No SAT timeout is an exclusion.

## N2206. Sparse queue test and forced front read

All data exposed, zero-based raw positions. No fit/forecast split or language test. The common constant-shift paperclip with 60 ties was already excluded at 37 arbitrary indices in N2067. Here the deck instead swaps slots 0 and 1 according to a fixed flag at the input slot, then rotates left. No restriction on doubles. Same initial permutation at every panel, arbitrary shared set of at most 37 indices. All nine panels through end from raw 0 or 1.

aba_queue.py represents each position as a token, with only two new conditional tokens per update. A ciphertext prefix determines the sequence of inputs by inversion. Identical prefixes can therefore use common tokens. Two cardinality encodings (sequential, cardinality network), two starts, two equality sets (N2205's two or 72), CaDiCaL 195, 180000 conflicts each. All eight UNKNOWN. In each frame one generated 37-index example with the 72 ties passed with deck and flags pinned at 37 and failed at 36 under both encodings. aba_queue_blind.py hides those keys under the 72 ties at the same budget. Only raw0 sequential succeeded, at 120081 conflicts. Comparing its key with plant(0) gives 83/83 matching deck entries and physical inversion agrees on 1036/1036 positions. This is one recovery on two plants with two encodings each. Uniform generated inputs tied by components need not resemble real text. No exclusion or likelihood claim.

aba_rank.py independently treats switches as free. A positive slot h at tick t before tick 82 is root t+h if below 83. Otherwise it is the card sent to the back at u=t+h-83. A swap there sends root u+1. An ordinary step sends whichever card has been held at the front. That card entered on an ordinary step just before its original rank, or started at zero. Thus every possible rank gives required swap and ordinary masks. Intersect compatible masks for reads of a common slot. Unspecified bits can all be ordinary. Checked against all bit strings through n-1 transitions on sizes 3..9, and both N2205 witnesses.

Of 6806 ordered root ranks for (19,13), W1[44]~W1[74] and W3[26]~E3[27] permit 749 (start 0) or 696 (start 1). Adding W1[48]~W1[78] and W3[28]~E3[29] changes neither list nor the minimum runs per pair. This projection does not enforce equal update bits or any flags. At maximum run 14 only 24 or 22 pairs remain. Rank 19 is at most 12 or 11 respectively. By N2205 its displacement in W3 at raw 26 is at least 13. It had to reach the front at its root rank and stay there for at least 13 updates. Thus raw 12 is one of its holding steps in both frames. The observed W3[12] is itself 19. This forces input zero and its swap flag on, so input zero twice would give adjacent identical outputs. This consequence uses only the first two ties and the 14 cap. It does not assert such inputs occurred twice in succession. Both N2205 keys replay the front read. aba_backbone.py lists forced bits with all four ties.

Run uv run --no-project --with python-sat python -B experiments/NAME.py for aba_queue, aba_queue_blind, aba_rank and aba_backbone. Corresponding JSON files contain hashes and results. No held-out symbol was predicted.
