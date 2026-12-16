# Final four ordinary-header branches at D=33 and right S=8

Four-worker Painless found UNSAT in all four outstanding cases. Checked LRAT for [2, 13, 14, 35]; remaining width41 cases [], width40 cases [].

| Common second head | Four-worker Kissat portfolio seconds | Single-core proof solver seconds |
|---|---:|---:|
| 2 | 45.80 | 195.77 |
| 13 | 18.11 | 381.96 |
| 14 | 28.10 | 191.38 |
| 35 | 25.51 | 425.97 |

The proof times omit certificate checking. Each completed LRAT was independently checked twice against its exact CNF. The portfolio limit was 120 seconds and the proof solver limit was 600 seconds. N1014 validated the physical clauses on two known-key full-length plants and reconstructed all added clauses independently. N1015 tested the identical solver configuration on a known contradiction. The CNFs in this follow-up are unchanged from N1014.

Every panel starts with the same arbitrary deck, the first symbol is encrypted, and each of the 1036 previously exposed cells may use any input within the read window. Coordinates start at zero, include headers, and ranges are half-open. No held-out data or assumed plaintext equalities were used. Width 40 requires two adjacent possible width-41 second heads by the checked N1012 translation. The earlier N862 native negative covered this exact configuration; this follow-up tests independent proof coverage. The behavior of other offsets, independent decks, and unrestricted first inputs followed by a narrower read window is a separate question.

For an arbitrary fixed read set that prevents all possible adjacent repeats, the allowed slots are independent on the 83-cycle of step 41. At size 41 the gaps are forty 2s and one 3, giving a contiguous physical window since twice 41 is -1 modulo 83. At size 40 the forty gaps have three spare units beyond their minimum of two. If two spare units land in the same gap, one more read slot can be inserted. If all land in distinct gaps the mask is maximal at size 40. Enumeration in masks.py checks extension both by inserting every slot and by testing all translated width-41 windows. Modulo deck rotations there are 40 extendible shapes and 247 maximal irregular shapes. The latter are outside the contiguous-window proof. These counts concern possible configurations before fitting any ciphertext.
