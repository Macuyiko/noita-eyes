# Treat the stored rows as cuts in a circular reset stream

Test the circular variant of each frozen delimiter set. If a
panel has a delimiter, the ordinary phase at the start of its
stored row continues from the last delimiter in that same
row. Each delimiter outputs its reserved label and resets the
phase. A panel without a delimiter starts at phase zero.
Keep the stored direction and the two explicit raw framings.
No arbitrary phase choice is fitted.

Test cap 52 total codes for all six variants, with the same
20 billion tests or 100-second limit. Validate a full-size
physical plant generated at known wrap phases. Recompute
circular time independently. All ciphertext already exposed.
