# N1533: Edge-Stride Gap Closer (`s in {26, 27, 28, 55, 56, 57}`) Across 2-Class & 3-Class XGAK

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Motivation:** For Plain `K=27` (`space={0}`, letters `[1..26]`), the zero-letter-repeat stride band includes **`s in {26, 27, 28, 55, 56, 57}`** (notably `s=27=K` and `s=56=-27 mod 83`, which also have zero letter-to-space repeats, plus `s=26=K-1` and `s=57=-26 mod 83`), which were omitted when prior sweeps (`N1517`, `N1525`, `N1527`, `N1529`, `N1531`) used `[29..54]`.
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `max_wlen=12`):
  1. `2C_N1517_EDGE6`: ALL `14,637` unique non-cyclic `B` from `N1517` (`3,403` `swap(a,b)`, 10-range sub-deck shuffles, disjoint block swaps `w=2..41`, `43x82` cyclic conjugates, `TOP4` double-cuts, extended `PM_FLR`/`MSVC` seeds, constants, Noita timestamps) x `6` edge strides = `87,822` rules (`cap=200k`).
  2. `3C_NONCAT237_EDG6`: ALL `237` non-catalog `B` from `N1525` in commuting 3-Class `VOWELS_5` x `6` natural relations x `6` edge strides = `8,532` rules (`bracketed d=0,3,8, cap=500k`).
  3. `3C_16PARTS_EDGE6`: ALL `16` non-vowel & semantic 3-Class partitions from `N1527`/`N1529` (`ALPH_HALVES, EVEN_ODD, ETAOIN6, ETAOINSHR9, RARE10_COMM16, FREQ_TOP5, QWERTY_TOP/HOME/BOT/LEFT, SCRABBLE_1PT, PHON_LIQ_NAS/STOPS/VOICED, MOD3_RES0, PRIME_IDX`) x `TOP8 B` x `6` rels x `6` edge strides = `4,608` rules (`bracketed d=0,3,8, cap=500k`).
  4. `3C_PRE4_EDGE6`: `PRE-STEP` (step-first, emit-second) `{ALPH, EVEN, ETAO, SCRA}` (`N1531`) x `TOP8 B` x `6` rels x `6` edge strides = `1,152` rules (`cap=500k`).
- **Total:** `102,114` completely 0%-tested arbitrary-$P_0$ edge-stride rules (`387.6s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations (at `s = 27`)
- `CALIB 2C s=27 swap(0,41)`: **`status=1`** (PASS)
- `CALIB 3C s=27/54 ALPH FO`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `2C_N1517_EDGE6` (`14,637 B` x `6` edge strides) | 87,822 | 87,822 (100.00%) | 0 | 0 | 120.8s |
| `3C_NONCAT237_EDG6` (`237 B` x `6` rels x `6` strides) | 8,532 | 8,532 (100.00%) | 0 | 0 | 128.8s |
| `3C_16PARTS_EDGE6` (`16` parts x `TOP8` x `6` x `6`) | 4,608 | 4,608 (100.00%) | 0 | 0 | 106.5s |
| `3C_PRE4_EDGE6` (`4` PRE parts x `TOP8` x `6` x `6`) | 1,152 | 1,152 (100.00%) | 0 | 0 | 31.5s |
| **Total (`N1533`)** | **102,114** | **102,114 (100.0000%)** | **0** | **0** | **387.6s** |

## Scope Boundaries / Revisit Conditions
- 0 `CAP`s across all `102,114` tested rules.
- `N1501`/`N1512`/`N1516` `B` sets at edge strides `{26,27,28,55,56,57}`, unbracketed `d=0,3,8` in 3-Class, `OMIT_PREV`, and strides in `[1..25] U [58..82]` remain outside this experiment's scope.
