# Bidirectional constant-step wheel

Test a simpler reversible cipher. Put the 83 labels on one arbitrarily
ordered wheel, use a contiguous read window of width K and a common reset,
and let each readable slot choose one fixed direction. Emit the selected
card and rotate the wheel by +S or -S according to that direction. Every
input at a state remains available. Restrict K to 27 or 37 and S to
K through 41. The reflected step 83-S gives the same choices. Both
directions move an emitted card out of the read window, so this model
forbids doubles by design. Check resets before raw 0 and raw 1. No
plaintext alignment, language, or numerical chart is assumed.

First apply an exact necessary return-gap test to the entire corpus. If a
card returns after d cells, its displacement is S times a sum of d signs.
That displacement must equal a difference of two legal read slots modulo
83. Then couple the sign sums through a common ciphertext prefix trie.
The trace projection drops the map tying a direction to a fixed slot, the
read locations, and the permutation key. Treat SAT as survival of the
projection. Directly check exclusions through exhaustive tiny physical
walks and recheck any single-gap mismatches with an independent graph of
reachable displacements. Use 16 workers and 8 seconds per projection case.

Run the exact model on surviving settings with the full corpus, using one
fresh planted cipher preserving the observed shared prefix branching for
that framing and setting. Require the unknown key search to recover a
valid full witness on the control before the same-budget Eyes attempt.
Use 16 workers and 15 seconds per exact solve. Record any cap separately,
along with active search and presolve times. All target cells were
previously exposed. Sole target corpus is data/corpus.json.
