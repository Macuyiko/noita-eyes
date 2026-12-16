# N923 whole-card paths conditioned on adjacent head pairs

Start with N921 position domains and N922 adjacent head-pair relations
at 83 cards, D33, right S8 and K41 with all 83 first heads. For each
card trace, track both its current slot and current head. Use exact
forward/backward support through the current head-pair chain and binary
emission trace. Repeat with the intersection of all cards' supported
pairs and with pooled initial slot domains at the shared root. Equal
round snapshots, six rounds or 120 seconds per dataset, checked between
rounds. Evaluate both full frozen N913 positives and full Eyes. The
relaxation still allows different complete head words for different cards.
No key fit, plaintext ties or language assumptions.

Use a native bitset implementation and check exact supports on 300
seeded tiny cases by exhaustive head words and start positions.
Record per-round pair and root changes and the first card responsible
for each pair deletion. Test both planted trajectories at every round.
Independently replay a deterministic prefix of up to 12 target deletion
certificates at each round using explicit position sets. Do not claim
an exclusion without full independent validation of its removal chain.
Practical payoff is any newly fixed head, empty support, or at least
one target root position removed beyond N921. Save final pair and root
domains, frozen input/key/code/native hashes and raw inclusive-header
zero-based coordinates. All data previously exposed.
