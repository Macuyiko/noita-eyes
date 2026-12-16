# N2231 ? What one previous input can change

All cells previously exposed, no blind prediction. Raw zero-based header-inclusive
coordinates, half-open. Assume all five plaintext matches in branch_phase.windows
(154 pairs, including 94 beyond the 60 repeat-supported pairs). Read deck[h],
then permute positions by a function of the previous and current input.
Fixed injective input slots. Reset each panel. No ciphertext arithmetic.

## A necessary plaintext inequality

Two decks define a bijection on labels by reading the same slots. Moving both
by the same permutation preserves it. From the second input of a matched
passage onward, both previous and current inputs agree, so that bijection
is constant through the deck immediately following the passage.

At W1[35], E2[40], W1[65], E2[75] the maps form a square. Let G be H5
(W1 to E2), S be W1S, F be H6 and T be H1. Then T G = F S.
Interior reads give G(25)=3 at W1[33], F(23)=77 at W1[63], and
T(61)=77 at E2[65]. Consequently S(25) cannot equal 23, since that
would give T(3)=T(61). Yet at W1[33] and W1[63] the same input slot
actually holds 25 and 23. The two updates there must differ to change
that map. This proves W1[32] and W1[62] must be different inputs.

The first input pair occurs at W1[33] and E2[38], the second at W1[63],
W1[93] and E2[73], by the assumed ties. Any choice of a default shuffle
per current input therefore needs at least two departures. This bound
counts exceptional reads, not total distinct shuffles.

## Attainment with unrestricted slots

lag_one.py takes N2093, exchanges the destinations 46 and 76 after input
45 and undoes that exchange before the old 46 action when reading 76
after 45. That single override fires exactly at W1[33] and E2[38].
All 1036 cells from raw 0, all 83 slots, no universal double guard.
This is one direct construction. It has many arbitrary ordinary permutations.

## Different construction with a guard

lag_pair.py and lag_pair_fit.py use the N2093 relative charts to link
the decks at matched input pairs. Color the input classes so distinct
required transitions have distinct ordered pairs (50 attempts). Select
37 readable cards per chart disjoint from the next set (2000 repair
passes maximum, seed 2231). Stack current and next readable lists and
nine remaining cards. Derive each move from consecutive decks. Slot
37+h always moves to h, so no emitted card can be read immediately.
Unseen contexts use left rotation by 37. Common raw 1 reset, header
excluded. All 1027 cells fit. Of 791 used contexts 673 occur only once.
No claim of a two-departure solution with this guard or alphabet.

Run lag_one.py, lag_pair_fit.py then lag_pair_audit.py. The audit decodes
using inverse positions, encrypts by moving cards, checks every equality,
all legal transitions, a relabeling and 32 generated corpora per key.
These are implementation checks, not blind recovery. File hashes in
lag_pair_audit.json. Neither construction is a paperclip or language solution.
