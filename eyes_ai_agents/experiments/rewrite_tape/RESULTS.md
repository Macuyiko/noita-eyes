# A reversible head that rewrites the last eye it read

Three five-cell patterns rule out a read-only, uniquely decodable
left/right tape of any size. Allowing a rewrite after every read
still gives zero fits on an 83-slot tape across the tested rewrite
permutations, in either raw-0 framing.

## Forced direction

An input moves the pointer left or right by one after rewriting the
departing slot with a fixed permutation U. It emits the eye at the new
slot. This update is reversible given the direction. Both available
directions must emit distinct values at each observed step. Each panel
has its own unrestricted starting tape. The first visible eye reads
the starting slot, and the first move can be set to the right by
reflecting that panel's tape.

At step t, a turn back enters the slot just vacated at t−2, which now
holds U(c[t−2]). The head must turn exactly when c[t] equals that
value. Otherwise the machine would either emit the wrong eye or have
two possible directions for the same output. This reconstructs the
whole path from U and the ciphertext. Consecutive visits to a slot
must agree with one application of U. The unused neighbor is checked
at every step, including by constraining unvisited slot values.

With U equal to the identity, a five-cell word A B C B D with four
distinct values fails. The return to B forces a turn, and B's two
neighbors have already read A and C. The three raw witnesses are
W2[20:25), E3[26:31), and W3[25:30). They apply even on a separate
read-only tape for each panel and do not rely on a circumference.

## Rewrite search

The mutable test fixes the tape at 83 slots and allows repeated
labels and unrestricted starting tapes. It enumerates all 3,015,058
descriptions of U obtained by conjugating a nonzero-slope affine
permutation modulo 83 through each of the 443 charts from N1109.
The same U applies to both directions and all panels. There is no
language model, alphabet alignment, or hypothesized shared input.
Neither the Eyes nor the fixed global label-renaming control has a
survivor when raw 0 is included or treated as external.

Two planted controls recover their exact U uniquely, up to redundant
chart descriptions, using the first seven panels. Freezing U recovers
232/232 held-out directions on each plant, up to the first-direction
reflection convention. The held-out ciphertext is used to decode
those directions. The verifier also applies the inverse moves to
restore every planted starting tape.

The independent checks cover all 18,090,348 descriptions across the
six cases and compare the reconstruction to brute force on 4,356
small words. The full 1,036-symbol Eyes corpus was already exposed.
Positions are zero-based and header-inclusive with half-open ranges.
Hashes of the data, source, and recovered control permutations are
in the receipts. An arbitrary rewrite permutation, a different
circumference for the mutable tape, and writes depending on direction
or hidden state are outside the exclusion.
