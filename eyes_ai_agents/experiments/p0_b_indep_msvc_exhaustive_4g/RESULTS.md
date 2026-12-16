# 100% Exhaustive 2^32 MSVC rand() / Petri CFastRandom (8.59B Decks) B-Independent P0 Screen (N1287)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Petri Purho's `poro` engine (`docs/RS02_creator_code_poro.md`) uses `CFastRandom` (`MSVC rand()`: `st = (st * 214013 + 2531011) & 0xffffffff`, `(st >> 16) & 0x7fff`) seeded via `seed^12`, `time*time`, pointers, and hashes. Scanning **100.0000%** of all `2^32 = 4,294,967,296` states (`2^31` distinct 15-bit output streams, each state paired with `st ^ 0x80000000`) in BOTH `BWD` and `FWD` Fisher-Yates (`8,589,934,592` total states) simultaneously covers **every** possible seed, `seed^12`, hash, timestamp, and warm-up count, completely **independently of `B`** (valid for any arbitrary unknown secret `B in S_83`).
- **Filter Coverage (Zero Opening-Length Blind Spots):** Runs **both** `check_strong_both` (`F2`: `E1[4]=SP`, `F4`: `NOSP_6`) **and** `check_sym_both` (`W2[3]=SP`, `W2[4]=SP`, `E1[5]=SP`) across BOTH Plain `R^s` and exact `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`.
- **Mandatory Planted Calibration:**
  - High 32-bit state `st = 3,456,789,012` (`MSVC_BWD`, symmetric `W2_SP4`: `E1="this "`, `W2="the "`): recovered `found = True` (`code=31`).
- **Results (`892.86s` total on 24 threads):**

| Exhaustive Sweep (100% of `2^32` States) | States | Total Raw | Key High-Precision Codes | Time |
|---|---:|---:|---|---:|
| `EXHAUSTIVE_MSVC_BWD` | 4,294,967,296 | 20,930 | `F4=0`, `F2+p6=0`, `E1_SP5=0`, `code 12/112: 20`, `code 31/131: 30` (15 unique pairs) | 466.81s |
| `EXHAUSTIVE_MSVC_FWD` | 4,294,967,296 | 21,242 | `F4=2` (1 unique pair), `F2+p6=0`, `E1_SP5=0`, `code 12/112: 32`, `code 31/131: 26` | 426.05s |
| **Total** | **8,589,934,592** | **42,172** | **0 coherent openings** | **892.86s** |

- **Direct Inspection of Highlights:**
  - Unique `F4` pair `st = 733,692,578` / `2,881,176,226` (`MSVC_FWD`, `lay=2`, `sh=0`, `s=23`): decodes `E1="behin[1][75]..."`, `W2="befors..."`, `W3="befor_..."`, `E3="beforf..."` with random `pos 0` headers (`64, 20, 48, 62, 10, 52, 66, 14, 5`) — birthday coincidence falsified immediately at `pos 6`.
  - All `code 31/131` (`once_/one_`, `folk_/for_`, `what_/who_`) and `code 12/112` (`for_/four_`, `see_/seal_`) highlights have `sh=1` garbage headers or out-of-alphabet symbols at `pos 5..6` -> `0` coherent openings.
- **Exact Exclusion Scope:** Excludes **100%** of `MSVC rand()` / Petri `CFastRandom` Fisher-Yates (`BWD` & `FWD`) initial decks `P_0` under Plain `R^s` or `OMIT_PREV` `R^s` opening (`SP0_A1`, `A0_SP26`, `ASCII-32`; `shift_t0 in {0, 1}`) across both standard and symmetric opening lengths (`W2[3]=SP`, `W2[4]=SP`, `E1[4]=SP`, `E1[5]=SP`, `NOSP_6`) for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only if `pos 0` applies a non-`R^s` step (`P_1 = P_0 o U_digit` / `P_0 o B`), non-`R^s` opening steps, or non-standard alphabets.
