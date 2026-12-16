# 3-Generator Vowel / Consonant / Space R3 Sweep (N1260)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** 3-generator Vowel/Consonant/Space R3 with **ARBITRARY UNKNOWN `P_0 in S_83`**:
  - Space (`p == 0`): `P <- P o B`
  - English Vowels (`p in {1, 5, 9, 15, 21}`): `P <- P o R^{s_v}`
  - Consonants (remaining 21 letters in `1..26`): `P <- P o R^{s_c}`
  Exploits exact commuting deduplication of `R^{s_c}` / `R^{s_v}` on `privW` & `privE`, bracketed `E1/W1` word-boundary spaces (`z[29]=z[32]=z[37]=2`), max vowel run 2 (3 in H5), max consonant run 4 (5 in H5), full 4-map `H5+W1S+H1+H6` strict 1-to-1 slot distinctness, and `W1[63:93)` 3-class replay (`300k` cap).
- **Planted Calibration:** `s_c=35, s_v=70 (2*s), MONGEAN_0, K=27` -> **recovered `status=1`** (`14,513` nodes, `48` leaves).
- **Real-Corpus Results (`16` flagship `B` x `82` strides = `1,312` rules per relation, `7,872` total, `115.7s`):**
  - `V_ZERO_C_Rs` (`s_v = 0`): **`1,312 NO, 0 SAT, 0 CAP`** (`23.49s`)
  - `C_ZERO_V_Rs` (`s_c = 0`): **`1,311 NO, 0 SAT, 1 CAP`** (`13.17s`)
  - `V_2x_C_Rs` (`s_v = 2s`): **`1,308 NO, 0 SAT, 4 CAP`** (`29.51s`)
  - `V_NEG_C_Rs` (`s_v = -s`): **`1,310 NO, 0 SAT, 2 CAP`** (`15.77s`)
  - `V_Sp1_C_Rs` (`s_v = s+1`): **`1,310 NO, 0 SAT, 2 CAP`** (`18.66s`)
  - `V_Sm1_C_Rs` (`s_v = s-1`): **`1,311 NO, 0 SAT, 1 CAP`** (`15.09s`)
- **Additional `B`-Independent Check:** Tested all `6,724` affine initial decks `P_0(x) = (a*x+b) mod 83` x `s in 1..82` on `pos 1..6` across `E1/E4/W2/W3` (`K=27`, no space in `pos 1..5`) for *any* unknown `B in S_83` -> **`0 / 6,724` survivors**.
- **Conclusion:** **`7,862 NO, 0 SAT, 10 CAP`** across all 6 Vowel/Consonant/Space 3-generator relations.
