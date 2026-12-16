# 100% Exhaustive Park-Miller 16807 (2^31 - 2 States) B-Independent P0 Screen (N1283)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Petri Purho's `poro` engine and Noita's Lua/C++ RNG (`SetRandomSeed(world_seed, x, y)`) both use Park-Miller `16807` (`state = (state * 16807) % 2147483647`, float-floor draw `int(state * 4.656612875e-10 * (i+1))`). Because `PM16807` has only `2^31 - 2 = 2,147,483,646` non-zero states, scanning **100.0000%** of the entire state space simultaneously covers **every** possible integer seed, **every** Noita `SetRandomSeed(world_seed, x, y)` hash output, **every** Unix timestamp (1970–2038+), and **every** warm-up step count `k in [0, 2^31 - 3]`, completely **independently of `B`** (valid for any arbitrary unknown secret `B in S_83`).
- **Model & Filter:**
  - Both backward (`i = 82..1`) and forward (`i = 1..82`, C++ `std::random_shuffle`) Fisher-Yates shuffles -> `4,294,967,292` unique `P_0` decks.
  - Both Plain `R^s` and exact `OMIT_PREV` `R^s` across `3` alphabet layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`) and `shift_t0 in {0, 1}` on pre-first-space opening `pos 1..6` (`E1/W1/E2` vs `W2/W3/E3..E5`).
  - Ultra-high-precision strong filter capturing all `F4` (`NOSP_6`, 5+-letter opening & Silent Space), all `F1+F2` double-space pairs (`E1[4]=SP` & `W2[5]=SP`), and all `F2+p6` hits (`E1[4]=SP` + all 3 `B`-independent `pos 6` symbols `W2[6], W3[6], E3[6]` in alphabet).
- **Mandatory Planted Calibration:**
  - Planted high-31-bit state `st = 1987654321` (`E1="the a"`, `W2="this b"`): recovered `found = True`.
- **Results (`175.48s` total on 24 threads):**
  - `EXHAUSTIVE_PM16807_BWD` (ALL `2,147,483,646` states = 100%): `17` raw hits (`code 12`: `9`, `code 112`: `8`, `F4 = 0`, `F2+p6 = 0`) in `74.80s`.
  - `EXHAUSTIVE_PM16807_FWD` (ALL `2,147,483,646` states = 100%): `15` raw hits (`code 12`: `7`, `code 112`: `7`, `code 2`: `1`, `F4 = 0`) in `100.68s`.
  - **Direct inspection of highlight candidates:**
    - `PM16807_FWD st=544266518 lay=0 sh=0 s=31` (`E1="the "`, `W2="this "`): random `pos 0` headers (`8, 65, 12, 72, 21, 66, 24, 76, 64`), best bad count `49/120` chars across sequential `B_seq` and all `43` catalog `B` (Plain & `OMIT_PREV`), and `q=37` word-2 collision (`W2[12]` vs `W3[11]`, `|d_diff * 31| = 31 > 26`).
    - `PM16807_FWD st=1510979783 lay=1 sh=0 s=74` (`E1="see "`, `W2="searcn"`): non-word `searcn`/`searcr`/`searcy` and random headers (`0, 74, 28, 61, 21, 12, 19, 34, 47`).
  - **0 coherent opening hits across 100% of Park-Miller `16807` state space.**
- **Exact Exclusion Scope:** Excludes **100%** of Park-Miller `16807` float-floor Fisher-Yates (`BWD` & `FWD`) initial decks `P_0` under Plain `R^s` or `OMIT_PREV` `R^s` opening (`SP0_A1`, `A0_SP26`, `ASCII-32`; `shift_t0 in {0, 1}`) with standard English/Finnish opening words (`F4`, `F1+F2`, `F2+p6`) for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only for `PM16807` mod-draw (`st % (i+1)`) across all `2^31 - 2` states, non-`R^s` opening steps, non-standard alphabets/openings (e.g. 1-2 letter first word `E1[2]=SP`/`E1[3]=SP`), or non-R3 mechanisms.
