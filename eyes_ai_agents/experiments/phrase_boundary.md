# N2227. Three replacements cannot all have the same following separator

The N2212 repeated-field template is a hypothesis selected on exposed W1 and E2. N2213 adds E1. Raw coordinates, zero-based with header 0. No independent prediction, word or language identification. No limit on the number of trigger uses. Symbols read fixed distinct deck slots and then apply input-selected permutations.

## Two deductions without the binary or guard assumptions

Equal input substrings have identical internal patterns of ciphertext repetitions. Given equal read slots at both starts, a repeated card at the final read says the intervening product sent the initial slot to the final read slot. If the two final reads also have equal inputs, that fact must hold for both copies or neither.

* E2's proposed nine-input Y starts at 25, 62 and 97. The second symbol and the symbol immediately after Y have ciphertext pairs (76,57), (60,4), (54,54). Therefore the third follower cannot be the same input as either earlier follower. Only the repeated last eight inputs of Y are needed. This directly excludes identical spaces after all three copies, even with arbitrary entry decks.
* E2[39,66) and [74,101) are proposed equal (P and four inputs of Y). At their preceding and final positions the pairs are (3,61) at 38 and 65 and (77,77) at 73 and 100. So 38 and 73 must be different inputs. In particular a separator at 73 forbids that separator at 38.

## Trying a different follower on copy three

Now posit one special input called a space which selects B, and all other inputs select A. No consecutive spaces. The three fields in each panel start after a space and end before a space except for the third follower which is a nonspace. It could be punctuation or part of another word. Tokens 23,37,64,65,67 are spaces and 68 is ordinary in phrase_fold.words(). The second and third fields have a three-cell connector between them and the intervening P passage, so the connector is space, ordinary, space.

1. E2[24] and [36] are 1 and 49. E2[61] and [73] are both 77. Both intervals start with a space, Y, a space and one ordinary move. The starting slot and movement sequence agree. A space at 36 would duplicate the return at 73. Thus 36 is ordinary.
2. E2[38] is ordinary by the preceding template-only argument.
3. W1[54] and [59] both show 64. E1[54] and [59] show 3 and 49. The first three inputs of the two stretches match, ending with a space at 56. E1's next two inputs are ordinary and 59 is a space. If the third input of X were a space, its first two would be ordinary. W1 would perform the same five moves and finish at the same slot. Thus X's third input (raw 27,59,89 in W1) cannot be a space. If X contains a space, it can only be the second input.

In the proposed template, E1 and W1 must differ in at least one move in [25,29). Otherwise they enter the common text with the same deck and cannot differ at 33. At least one of their opening four-input fields must have an internal space. Each may have none, one at the second input, or one at the third. Six ordered distinct patterns. E2 has 34 possible nine-input field patterns. N2215 forces opposite actions at the edit (tokens 58 and 86). This gives 408 initial cases. None survives with six identical boundaries. With the changed third follower, 176 remain before filling the common interior.

## Enumeration

Use the full three tails from raw 24, common entry, N2213 input ties and structural no-doubles guard. In each partial assignment merge space slots, tied reads and equal entry slots. Propagate equality forward and backward for known A and B moves. Reject two cards simultaneously occupying one slot, inconsistent known input classes or an emitted card landing in a readable slot. Unassigned transitions are omitted. Branch through every remaining undecided interior token. Earlier prefix and suffix after the third follower are free in class except for forced neighbors. Their template ties are kept for included positions.

238521 distinct interior patterns survive this necessary screen. In the enumerated interior the three additional fixed ordinary tokens are 39, 41 and 26, proved above. Both values survive individually for each other initially optional position. These are partial schedules, not keys, independent trials, or likely plaintexts. All 48 generated guarded controls survive both the partial and completed planted assignments, including 24 for each boundary convention. They check the solver, not the authenticity of the template.

Compile experiments/phrase_boundary.cpp to tmp/phrase_boundary.exe with g++ -O3 -march=native -fopenmp -static. Run python -B experiments/phrase_boundary_run.py. Its JSON records input and source digests, planted key hashes, survivor-list digest, fixed entries and counts. Question marks represent unassigned classes.
