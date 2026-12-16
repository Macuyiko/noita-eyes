# 100% Exhaustive 2^32-1 xorshift32, 160M C# System.Random, and String-Hashed C++ mt19937 B-Independent P0 Screen (N1296)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Extends `B`-independent `P_0` screening (valid for **any** arbitrary unknown secret `B in S_83`) to three untested developer PRNG families, covering BOTH standard (`F2`, `F4`) AND symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings across Plain & `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`:
  1. **String-hashed C++11 `std::mt19937`:** `27,243` unique 32-bit hashes (`FNV-1a`, `DJB2`, `SDBM`, `CRC32`) of Noita/Finnish/English keywords & combos (`BWD` & `FWD`).
  2. **`C# System.Random(seed)` (Knuth subtractive generator — Olli Harjola / Unity C# standard):** `160M` seeds (`0..10M` + Unix `2017-01-01..2021-10-01`, `BWD` & `FWD` = `320M` decks).
  3. **100.0000% Exhaustive `xorshift32` (Marsaglia `(13, 17, 5)`):** ALL `2^32 - 1 = 4,294,967,295` non-zero states (`BWD` & `FWD` = `8.59B` decks), covering every possible seed, hash, timestamp, and warm-up count.
- **Mandatory Planted Calibrations:**
  - `XORSHIFT32_BWD` (`st = 3,210,987,654`, `W2_SP4`): `found = True`
  - `CSHARP_RAND_BWD` (`st = 1,600,123,456`, `W2_SP4`): `found = True`
- **Results (`865.4s` total on 24 threads; `8.91B` unique decks):**

| Sweep | Decks | Strong Hits | Breakdown | Time |
|---|---:|---:|---|---:|
| `MT19937_HASH_BWD` + `FWD` | 54,486 | 0 | `raw=0` | <1s |
| `CSHARP_RAND_BWD_160M` | 160,000,000 | 2 | `31: 1, 131: 1` (`once_[10]/one_r`), `F4=0` | 25.47s |
| `CSHARP_RAND_FWD_160M` | 160,000,000 | 1 | `112: 1` (`why_[48]/when_[79]`), `F4=0` | 24.85s |
| `EXHAUSTIVE_XORSHIFT32_BWD` (`100%` of `2^32-1`) | 4,294,967,295 | 71 | `F4=0, E1_SP5=0, code 2/102: 5` (`rustsh/suiteu/alcheq`) | 439.15s |
| `EXHAUSTIVE_XORSHIFT32_FWD` (`100%` of `2^32-1`) | 4,294,967,295 | 70 | `F4=0, E1_SP5=0, code 2/102: 2` (`whilem/subtro`) | 375.92s |
| **Total** | **8,909,989,076** | **144** | **0 coherent openings** | **865.4s** |

- **Direct Inspection of Highlights:** `XORSHIFT32_BWD st=3858353833` (`that_/the_`) and `st=2394672263` (`the_/than_`, `sh=1` garbage headers `[64],[40],[30],q,[80],i,[63]`) both decode random out-of-alphabet symbols post-word and random headers -> `0` coherent openings.
- **Exact Exclusion Scope:** Excludes **100%** of `xorshift32 (13,17,5)` (`BWD`/`FWD`), `160M` `C# System.Random` seeds, and `27,243` string-hashed C++ `std::mt19937` seeds under Plain & `OMIT_PREV` `R^s` standard/symmetric openings (`3` layouts, `shift_t0 in {0, 1}`) for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only for unsearched PRNGs (e.g. `xoshiro`, V8 JS, `std::seed_seq` multi-word), non-`R^s` opening steps, or `pos 0` non-`R^s` step.
