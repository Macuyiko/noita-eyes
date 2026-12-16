# Shared starting deck for a clean nine-panel survivor

After independent panel tests, use a shared initial
deck only for a recipe that replays all nine. Root of
a generic next-use chain determines the initial head
card from the ciphertext at the first event. The
first emission of its initial tail card is the spare
slot's first emission after that event. Its label, if
observed, must match across every panel sharing the
same head card. The distinguished initial slots
have directly encoded first-emission times.

Encode one distinct initial head and tail per used
generic input, no more than the remaining number of
input pairs, and distinct labels in every marked
slot. A card that never emits remains unconstrained.
Reconstruct all panel inputs from shared initial
head labels and replay a single completed deck.
Verify a planted joint control first, with words
pinned and then blind. Use 16 workers and 45
seconds per blind or eligible actual case. The
control uses the archived W3 key and word, with
other panel words generated at seed 977900 plus
the topology index. No proposed plaintext ties
or shared reset in the independent stage.
