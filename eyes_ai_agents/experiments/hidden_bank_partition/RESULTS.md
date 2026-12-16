# Full replay with independent hidden slots

A shared-reset key with six hidden banks replays every body
read in all nine panels. It uses 77 distinct read heads. Its
bank sizes are 3, 3, 4, 4, 4 and 65. The bank partition and
the decoded head words are in result.json. An independent
physical encoder reproduced all 1027 body eyes from those
words. The selected key was fitted to the exposed corpus and
supplies no language mapping.

For each bank, filter each panel to that bank's eye values.
An observed subsequence is possible exactly when successive
values differ and the initial hub card is never the first
value of a nonempty filtered panel. The hub always holds
the last eye emitted in its bank, or the initial hub card.
The current eye identifies its head uniquely if it is outside
the hub. Swapping it into the hub advances the decoder.
No assumed plaintext equalities are needed for this replay.

All 83 eye values occur in the bodies, so a bank cannot be
a singleton and each non-hub slot must be used as a read head.
Exact enumeration finds zero banks of size two, eight of
size three, and 177 of size four. Any partition with 19 banks
must save at least 12 slots relative to allocating five per
bank. A disjoint packing of the enumerated small banks
cannot achieve that saving. Thus this family needs at least
65 distinct heads. This is a lower bound, not an exact
optimum. A larger bank search could improve the six-bank
witness without overcoming the lower bound.

The frozen witness satisfies only 24 of 139 full legacy
groups, and 24 of 138 under either repair. The alignment
groups were unused in choosing the banks. This quantifies
the gap between physical replay and a candidate plaintext
interpretation. All 1036 cells exposed, raw 0 external.
Head word indices are body coordinates. Input and program
hashes are in the three result files. No prediction split.
