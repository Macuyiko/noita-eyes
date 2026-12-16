# N1572: Space-at-End Programmer Layout (`'a'=0..'z'=25, Space=26`; Finnish `Space=28`; Alnum `Space=36`) Across `3,577 B` & `3-Class`

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Motivation:** Because non-cyclic `B` does not commute with `R^{26}`, the standard 0-indexed programmer mapping `p = 26 if ch == ' ' else ord(ch) - ord('a')` (`'a'=0..'z'=25, Space=26`) with shuffle `B` is strictly distinct from `Space=0` with `B` (equivalent to `R^{-26} o B o R^{26}`), and was `0%` tested on `NONCAT237`, `PRNG10`, `OMIT_PREV`, `PRE-STEP`, Finnish `K=29`, Alnum `K=37`, Unbounded `max_wlen=0`, and `3-Class`.
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12` except `UNB0` `max_wlen=0`):
  1. **Part 1 (`SP26` across all `3,577 B` = `CAT43 + NONCAT237 + PRNG10` incl. Noita LuaJIT 2.1 + 9 engines):** Plain `K=27` (`114,464`) & `PRE-STEP K=27` (`114,464`).
  2. **Part 2 (Extended Space-at-End on `280 B` = `CAT43 + NONCAT237`):** `OMIT_PREV K=27` (`j_sp=26`, `6,160`), Finnish `K=29` (`j_sp=28`, `7,840`), Alnum `K=37` (`j_sp=36`, `3,360`), Unbounded `max_wlen=0` (`j_sp=26`, `8,960`).
  3. **Part 3 (`3-Class` Space-at-End, bracketed `d=0,3,8`):** `V5`, `ALPH`, `EVEN`, `ETAO` (`j_sp=26`), `FIN8V` (`K=29, j_sp=28`) x `TOP8 B x 6 rels x 28s` (`6,720`), plus `NONCAT237` `3-Class V5 j_sp=26` (`14,220`).
- **Script:** `r3_space_at_end_j26_all_modes_and_3c.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB1 SP26 LJ42 Plain`: `status=1`
- `CALIB2 SP26 FO PRE-STEP`: `status=1`
- `CALIB3 SP28 FIN29 M0`: `status=1`
- `CALIB4 3C_SP26 V5 M0`: `status=1`

## Results (`276,188` rules, `1,160.9s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `SP26_ALL3577_PLAIN` | 114,464 | 114,464 | 100.00% | 0 | 0 | 297.8s |
| `SP26_ALL3577_PRE` | 114,464 | 114,464 | 100.00% | 0 | 0 | 307.7s |
| `SP26_280B_OMIT` | 6,160 | 6,160 | 100.00% | 0 | 0 | 55.2s |
| `SP28_280B_FIN29` | 7,840 | 7,840 | 100.00% | 0 | 0 | 29.4s |
| `SP36_280B_K37ALN` | 3,360 | 3,360 | 100.00% | 0 | 0 | 38.4s |
| `SP26_280B_UNB0` | 8,960 | 8,960 | 100.00% | 0 | 0 | 0.2s |
| `3C_SP26_V5` | 1,344 | 1,343 | 99.93% | 0 | 1 | 25.0s |
| `3C_SP26_ALPH` | 1,344 | 1,342 | 99.85% | 0 | 2 | 22.7s |
| `3C_SP26_EVEN` | 1,344 | 1,343 | 99.93% | 0 | 1 | 20.9s |
| `3C_SP26_ETAO` | 1,344 | 1,342 | 99.85% | 0 | 2 | 23.8s |
| `3C_SP28_FIN8V` | 1,344 | 1,188 | 88.39% | 0 | 156 | 48.4s |
| `3C_SP26_NC237_V5` | 14,220 | 13,814 | 97.14% | 0 | 406 | 240.6s |
| **TOTAL** | **276,188** | **275,620** | **99.7943%** | **0** | **568** | **1,160.9s** |

## Scope & Interpretation
- **Observed:** `275,620/276,188` (`99.7943%`) exact `NO`, `0` `SAT`, `568` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` of all `255,248` `2-Class` Space-at-End rules across `CAT43 + NONCAT237 + PRNG10` (Plain, `PRE-STEP`, `OMIT_PREV`, Finnish `K=29`, Alnum `K=37`, Unbounded `max_wlen=0`), plus `20,372/20,940` (`97.29%`) in `3-Class` Space-at-End (`V5`, `ALPH`, `EVEN`, `ETAO`, `FIN8V`, and `NONCAT237` `V5`).
- **Revisit conditions:** Arbitrary unstructured `B`, unbracketed `3-Class`, or remaining `568` `3-Class` `CAP`s.
