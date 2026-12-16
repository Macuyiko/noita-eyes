# N2238. One current trigger fails without any passage matches

## Result and scope

Take the same unknown permutation of 83 labels at the start of every panel.
Read the current input slot. Only when it is a particular slot T may the
cipher exchange that slot with the previous input slot. Rotate right by
a constant S every step. No swap on the first read. The decision to skip
a permitted exchange can depend on the entire input history with a common
reset, so identical prefixes have identical decisions. The stored previous
input is the preceding numeric slot. The readable slots H are consecutive
in the physical circle and H and H+S are disjoint to guarantee no doubles.
No assumptions on the assignment of plaintext characters to H.

Neither raw [0,40) nor raw [1,40) on the nine panels can be generated.
Coordinates are zero-based, header-inclusive. No hypothesized plaintext
ties or external keys. Exposed corpus. This excludes the singleton trigger,
not the always-swap model where every input can trigger. It also leaves
sparse read sets, other base permutations and private resets open.

## Why the search covers all alphabet sizes in this model

Translate H to start at zero and reflect to make 1 <= S <= 41. The guard
requires K <= S. W2[21] = W2[23] = 12. On emission the card leaves from
a readable slot and at 22 it is hidden and cannot be swapped. Hence H
intersects H+2S, impossible at S <= 27. For each S in 28..41 enlarge H
to all of 0..S-1. Every smaller solution would use only some of these
inputs and still satisfy the guard. There are 483 (S,T) pairs, tested
separately for the two reset conventions.

## Necessary conditions used in the SAT check

Each prefix has a one-hot input, shared across identical ciphertext
prefixes by deterministic decryption. Starting slots form an unknown
permutation. For each observed card follow the interval since its previous
emission (or reset). It either travels undisturbed or it was the other
card in a swap. On emission i it was sent from h_i if there was no swap,
otherwise from h_(i-1). Subtracting elapsed rotations from a prospective
read slot must give that source, or the initial position on a first read.

If the card was displaced in between, use its last displacement j. It left
from T, so its slot at time t has to be T+(t-j)S modulo 83. The displacement
requires an actual swap at j with a different previous slot, and the card
must have been at h_(j-1) just before j. Recursively apply the same test
to that earlier time. At each swap at most one other card can take this
route. Flags are shared on identical prefixes. Any real encryption gives
a satisfying assignment by recording the actual displacements. The test
can ignore some interference, which only relaxes the problem.

## Checks

lag_max.py uses CaDiCaL 1.9.5 for a mandatory swap on T. lag_maybe.py uses
Glucose 4.2 for the optional version, with a separate event variable.
Each excludes 483 pairs per reset, with no unknowns under caps of 50000
and 25000 conflicts respectively. Both share the card tracking argument.
Each accepts 42 generated nine-panel controls per reset with known slots
and decks, including frequent optional swaps and skips for the second
test. These check necessity, not blind recovery. lag_audit.py checks the
grid, statuses and physical control replays by inverse card positions.
Run each with uv run --no-project --with python-sat python -B in that
order. File hashes and counts are in lag_audit.json.

The exploratory sequence went from direct deck SAT (lag_trig.py, many
caps) to a two-level path test (lag_track.py, four-copy assumption), then
an unrestricted-text one-level test (lag_free.py) and recursive tracking
(lag_victim.py). Only the final maximum-width grids are needed for the
exclusion. The earlier alignment-specific assumptions were dropped.

Separate observation about a trigger on the previous input only: with the
seven N2237 ties and a fixed guarded base permutation, the two distinct
card positions before W1[32] and [62] must merge by exchanging both into
the same current slot. That requires different previous slots, so a single
previous-input trigger cannot do it. This latter argument needs the ties.
