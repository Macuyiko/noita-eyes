# Sparse direct-position constraint formulation

Same known-chart common-reset cipher as N644/N645. This is a distinct
inference formulation, not another scheduling/budget retry of their DFS.
Shared initial positions q[card] permute0..12. Observed pair a,b must have
positive positions. Their min/max give read positions; the lower-position
card becomes pivot, the other moves to the lower position, and the old
pivot moves to the higher one. Unchanged position variables are shared
between steps. After the first pair, only the preceding pair's identities
can be the old pivot, enabling sparse reified updates. All-different
propagation is retained at each state. CP-SAT can learn conflicting histories.

Five static auxiliary inputs do not change cards; chart supplied. All66
heads allowed. No language, PT ties, alphabet cap or known initial deck.
Common reset is a hypothesis, not an established Eyes property.

Budget: OR-Tools9.15.6755, one worker,60 native seconds per calibration,
fixed seed646, first witness only. First fresh source646000 is the gate;
only if its first frozen key exactly recovers reserve inputs proceed to
646001..3. All four must pass before any actual numeric-chart search.
UNKNOWN is not exclusion; no retries or budget changes. Report validation,
solve status/runtime/counters/model size. No actual target fit here.

Sources: pinned N644 generator, fresh seeds, target lengths1036, random
pair/aux chart and common initial deck, iid71 inputs. Same train panels
E1,W1,E2,E4,W4,E5 (673 cells), reserve W2,E3,W3 (363). Freeze first train
key before reserve decoding. Target already exposed, used only for lengths.

Preflight: all84 recorded/exposed N645 tiny cases, compare native status
with exhaustive physical-deck oracles (29 positive,55 negative). Any
mismatch stops before large controls. Independent audit regenerates
sources, physically replays train/reserve keys and input codes, and checks
exact hashes. Tiny decisions are not large solver proof certificates.
Raw zero-based/header-inclusive/half-open coordinates. Success calibrates
given-chart common-reset recovery only, not arbitrary charts or plaintext.
