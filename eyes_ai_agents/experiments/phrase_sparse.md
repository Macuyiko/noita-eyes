# N2215. Two shared shuffles in the N2213 template

All three panels already exposed. Zero-based raw positions, header 0 omitted. No prediction split. Use phrase_fold.words() as a hypothesis. Each token reads a fixed slot, then applies A or B. Different tokens may coincide in a slot only with the same action. Neither the order of ciphertext labels nor the plaintext alphabet size matters.

Start with an arbitrary common deck immediately before raw 25. This relaxes the first 24 common inputs. Enumerate every subset of at most four of the remaining 63 template tokens to apply B. Every copy of a token has the same assignment. The count is template positions before copying, not occurrences or distinct letters. Extend survivors to raw 1 with all prefix inputs applying A.

Each time and card has a slot variable. Join common starting slots and repeated input reads. Equal slots must stay equal under the same action in either direction. Reject distinct cards forced together at one time or differently acting reads forced to the same slot. Optionally reject observed landings forced to be readable (structural no-doubles). Final landings without a successor are omitted. These necessary checks do not complete the partial maps on 83 slots.

| B tokens | enumerated | raw 25 | raw 1 | guarded raw 25 | guarded raw 1 |
|---|---:|---:|---:|---:|---:|
|0|1|0|0|0|0|
|1|63|0|0|0|0|
|2|1953|0|0|0|0|
|3|39711|315|311|0|0|
|4|595665|14854|14559|202|202|

The two guarded lists coincide. Each has exactly two of the three opening variable fields X,Y,Z marked once apiece, one of tokens 58 and 86, and one other mark. The last is in C in 177 cases, early D in 20, or the start of P in 5. This describes the filtered schedules only.

Independent proof even for more than two actions. W1[34] and W1[51] both equal 26. E1[34] and E1[51] equal 51 and 31. The template gives common reads at the endpoints and common actions in [34,51) except possibly 50. Identical action sequences would carry the first slot to the last in both decks or neither. Thus tokens 58 and 86 must act differently. No shared initial deck or no-doubles assumption needed for this proof.

Build phrase_sparse.cpp with g++ -O3 -fopenmp -static into tmp/phrase_sparse.exe then run python -B experiments/phrase_sparse.py. JSON records input and source digests and masks with bit 0 for token 24. Thirty unguarded and thirty guarded generated schedules checked at their known keys. Sample comparisons with independent Python fold for collisions and landing checks. No null significance or physical key claim.
