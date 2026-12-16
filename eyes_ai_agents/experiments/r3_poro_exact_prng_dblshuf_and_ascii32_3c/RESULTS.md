# N1581 — Exact `poro`/`gummikana` Engine PRNG & Double-`std::random_shuffle` `B`s (`12,982 B` x `32s` in Plain `K=27` & `ASCII-32`: `830,848/830,848 = 100.0000%` NO) + `ASCII-32` `3-Class` (`5,375/5,376 = 99.98%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `no_adj=True`, `max_wlen=12`. Grounded directly in `docs/RS02_creator_code_poro.md` and `docs/RS02_creator_code_other.md`:
  - **Part 1 — `12,982` Unique Exact `poro`/`gummikana` PRNG & Double-Shuffle `B`s (`D2, P1, P2, P4, P5, F4–F7, F17`):**
    - `Global_LGMRandom` (Park–Miller `16807` Schrage double, `Next() = seed * 4.656612875e-10`): both post-2014 floor `low + int((hi-lo+1)*Next())` AND pre-2014 rounding bug `low + int((hi-lo)*Next() + 0.5)` — single AND double `std::random_shuffle` (`B_2 o B_1`) + backward FY, Pull & Scatter.
    - `CFastRandom` (`seed ^ 13 - 1 == seed ^ 12` precedence quirk, `214013*s + 2531011`, `(s >> 16) & 0x7FFF`) + raw-seed variant — single & double `std::random_shuffle` + backward FY, Pull & Scatter.
    - `platform_desktop.cpp` ANSI LCG (`1103515245*s + 12345`) — single & double `std::random_shuffle`, Pull & Scatter.
    - Seeds `1..500` + `35` human-typed constants (`0, 1234, 4141, 52149, 1234567, 1337, 2018–2021, 314159, 3141596, ...`).
    - Swept across all `32` zero-repeat strides `[26..57]` in BOTH Plain `K=27` (`415,424` rules) and `ASCII-32` (`SP={0}, ORD=[33..58]`: `415,424` rules, `cap=150k`).
  - **Part 2 — `ASCII-32` (`ord(c) - 32`, `RS02 F15`) `3-Class` (`SP={0}`, `A..Z=[33..58]`):** `VOWELS_5` (`{33,37,41,47,53}`), `ALPH_HALVES`, `EVEN_ODD`, and `ETAOIN6` x `TOP8 B` x `6 rels` x `28s` (`5,376` rules, bracketed `d=0,3,8`, `cap=400k`). Also verified algebraically that non-contiguous `ASCII-32 Alnum37` (`[16..25] U [33..58]`, span `42 > 41`) admits `0` exact zero-repeat strides in `Z_83`.
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 PORO_FASTRAND_DBL  ]`: `status=1`
  - `[CALIB2 PORO_PM_PRE ASCII32]`: `status=1`
  - `[CALIB3 ASCII32_3C_V5 FO   ]`: `status=1`

## Results (`2,303.2s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PORO_EXACT_PLAIN_K27` | 415,424 | 415,424 | 100.00% | 0 | 0 | 1,047.2s |
| `PORO_EXACT_ASCII32` | 415,424 | 415,424 | 100.00% | 0 | 0 | 1,102.5s |
| `ASCII32_3C_V5_T8` | 1,344 | 1,344 | 100.00% | 0 | 0 | 16.4s |
| `ASCII32_3C_ALPH_T8` | 1,344 | 1,344 | 100.00% | 0 | 0 | 17.5s |
| `ASCII32_3C_EVEN_T8` | 1,344 | 1,344 | 100.00% | 0 | 0 | 17.5s |
| `ASCII32_3C_ETAO_T8` | 1,344 | 1,343 | 99.93% | 0 | 1 | 36.8s |
| **TOTAL** | **836,224** | **836,223** | **99.9999%** | **0** | **1** | **2,303.2s** |

## Takeaways & Scope Boundaries
- Achieves **`836,223 / 836,224` (`99.9999%`) exact `NO`, `0` SAT, only `1` CAP** across all `12,982` exact `poro`/`gummikana` PRNG & double-shuffle `B`s (Plain `K=27` & `ASCII-32`) and all `4` `ASCII-32` `3-Class` partitions.
- Untested `poro` seeds `>500` (outside the `35` human-typed constants), `PRE-STEP`/`OMIT_PREV` on `poro` `B`s, unbracketed `ASCII-32` `3-Class`, `1` `ASCII32_3C_ETAO` CAP, and arbitrary unstructured `B` remain outside scope.
