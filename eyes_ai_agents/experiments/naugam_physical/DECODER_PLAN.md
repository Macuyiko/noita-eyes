# Decoder-driven first-appearance search

Use the same frozen parameters, common reset, no head ties
and two-thirds splits as the physical CP-SAT calibration.
Maintain the original slot index of each card after literal
swaps. An already named card uniquely determines the next
head or makes the prefix fail. At a first appearance branch
over unnamed initial slots, constrained by the single-card
domains and each panel currently requiring that same card.
Process forced steps before branching. Search smallest
available domain first; use seeded order to break ties and
order initial slots. This is exact through each explored
branch. One run per case, 2,000,000 nodes per run. A capped
search without a key remains UNKNOWN.

Test planted case and both target framings. Replay every
returned key literally and apply it without refitting to
the same reserved cells. Cross-check tiny cases against
brute force. All 1036 target cells previously exposed.
