# Shared reversal decisions and fixed slot classes

The nine-eye screen found one distinct motif and rejected none of the
N553 common-reset survivors. A separate, prospectively specified
18-eye screen considered all five distinct motifs with at least five
repeated positions.

| Framing | Passed all five separately | Excluded | Capped | Smallest surviving K |
| --- | ---: | ---: | ---: | ---: |
| Raw0 included | 526 | 4 | 0 | 9 |
| Raw0 external | 548 | 14 | 0 | 5 |

Each witness assigns distinct cards to distinct starting slots and
uses one update per step for all cards. A read slot must keep the
same binary class within the motif. The final read does not constrain
the final update because there is no following observation.
The 20,000-prefix cap was never reached. The maximum was 5,899.

With raw0 external, both K=4 cuts fail E4 raw[51:69).
The only remaining K=5 cuts are 27 and 56, which are the same
construction under reflection of the slots. All other rejected
parameter pairs fail E3 raw[4:22). There are 14 distinct
parameter/window exclusions across the two framings.

The independent checker replayed all 5,404 retained 18-eye witnesses
using literal decks. It independently enumerated update histories
and class assignments to reproduce all 14 distinct exclusions.
The three literal 18-eye plants passed. An initially chosen
negative fixture mistakenly treated a two-step return as impossible.
Its pre-target assertion failed, and it was replaced with a true
adjacent-repeat negative. No target settings changed. Input, code,
and plant key hashes are in the JSON results.

These are local keys with separate entry decks and class assignments
for separate motifs. A full-panel or shared-reset key would need to
carry a single class assignment and consistent card history across
the whole corpus. No plaintext was inferred. All 1,036 cells were
previously exposed. Raw coordinates are zero-based, header-inclusive,
and half-open.
