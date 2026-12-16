# N1276: Exact Python 3 & Python 2 `random.shuffle` `B`-Independent 160M-Seed `P_0` Screen (`320M` Decks)

## 1. Motivation & Bit-Exact Verification
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive.
- **Motivation:** Petri Purho's public repos include offline Python tooling (`RS02 R6: run_me.py`). CPython's `random.Random(seed)` uses `init_by_array([19650218], [seed])` (completely different from C++ `std::mt19937`), and `random.shuffle` uses `_randbelow` via `getrandbits` (Python 3) or 53-bit float draw `int(random()*(i+1))` (Python 2).
- **Verification:** `scratch/p0_b_indep_python_mt.py` verified bit-for-bit against CPython stdlib `random.Random(seed).shuffle(list(range(83)))` across 7 test seeds (`0, 1, 42, 1234, 1234567, 1600000000, 1633228799`) for both Python 3 and Python 2; planted `PY3_SHUFFLE` (`seed=1600000555, s=35`) recovered `found=True`.
- **Zero `B` assumptions:** Valid for **any** arbitrary unknown secret `B in S_83`.

## 2. Results (`156.6s` total, 24-thread Numba)
| PRNG (`160M` seeds `0..10M` + `2017..2021`) | Plain (`tot / F2 / F4`) | `OMIT_PREV` (`tot / F2 / F4`) | Time |
|---|---:|---:|---:|
| `PY3_RANDOM_SHUFFLE` (`_randbelow`) | 53 / 0 / 0 | 21 / 3 / 0 | 85.08s |
| `PY2_RANDOM_SHUFFLE` (`53-bit float`) | 48 / 0 / 0 | 19 / 1 / 0 | 71.54s |
| **Total (`320M` decks)** | **101 / 0 / 0** | **40 / 4 / 0** | **156.6s** |

- **`F4 (NOSP_6) = 0`** across all `320M` Python `random.shuffle` decks (both Plain & `OMIT_PREV`).
- The two `sh=1` `ASCII-32` double-space `OMIT` `F2` candidates (`1578607350` `say_`/`same_` `s=66`, `1605775467` `one_`/`once_` `s=22`) decode `pos 0` headers to random non-alphanumeric ASCII symbols (noise; `0` coherent openings).
- **Cumulative `B`-independent `P_0` coverage:** **`4.96 BILLION`** unique PRNG `P_0` decks (`31` PRNG variants × `160M` seeds) + **`21,643`** non-PRNG structured/keyword decks = **`0` coherent hits**.
