# All-83 Single-Slot Space Position Closure (Internal `j_sp in [1..26]` & External/Reserve `j_sp in [27..82]`) Across Non-Affine Decks (`N1771`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, zero `d=0,3,8` pinning, `cap=200k`), testing **every single non-zero Space slot `j_sp in [1..82]`** on the 83-card deck:
  - **Part 1 — All `26` Internal Space Positions (`j_sp in [1..26]` inside `[0..26]`):** Letters occupy `[0..26] \ {j_sp}` (`26` slots), Space occupies `j_sp`. All `30` zero-repeat strides `s in [27..56]`. Tested across `NA26` (all `26` non-affine `CAT43`; the `17` affine `CAT43` are universally closed for ALL readouts by `N1759`!) in Plain, `PRE-STEP`, and Format-Free `ZFREE` (`no_adj=False, max_wlen=99, max_adj=3`), plus `B274` (`194` non-affine `NC194` + `80` `NEW80` across 2D-Grid/Feistel/DLog/Physical) × `10` core strides.
  - **Part 2 — All `56` External / Reserve Space Positions (`j_sp in [27..82]` outside `L26 = [0..25]`):** Letters occupy `[0..25]`, Space occupies `j_sp` (covering `j_sp = 26`, bottom-of-deck `j_sp = 82`, midpoint `j_sp = 41`, etc.). Exact zero-repeat stride condition `(L26 + s) cap (L26 U {j_sp}) == empty` (since `R^s` is applied ONLY after a Letter, not after a Space), yielding `6..31` valid strides for every `j_sp in [27..82]` (`961` total `(j_sp, s)` pairs). Tested across `NA26` in Plain, `PRE-STEP`, and `ZFREE`, plus `B274` × top-5 valid strides per `j_sp`.
- **Script:** `scratch/r3_all83_space_slot_positions_nonaffine_2c.py`.

## 2. Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1` | Internal Space `j_sp = 13` Plain (`s=30, MONGEAN_0`) | `status = 1` (**PASS**) |
| `CALIB2` | Internal Space `j_sp = 26` `PRE-STEP` (`s=31, KLONDIKE_p1`) | `status = 1` (**PASS**) |
| `CALIB3` | External Space `j_sp = 82` (bottom of deck) Plain (`s=26, MONGEAN_0`) | `status = 1` (**PASS**) |
| `CALIB4` | External Space `j_sp = 41` (midpoint) **DUAL** (`s=47`, adjacent `"  "` + 14-letter word) | `strict = 0, zfree = 1` (**PASS**) |

## 3. Exact Results (`258,772 / 258,772 = 100.0000%` Exact `NO`, `0` SAT, `0` CAP, `731.7s`)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `INT26_SP_NA26_PLAIN` (`j=1..26 x 30s x NA26`) | 20,280 | 20,280 | 100.00% | 0 | 0 | 62.9s |
| `INT26_SP_NA26_PRE` (`j=1..26 x 30s x NA26 PRE`) | 20,280 | 20,280 | 100.00% | 0 | 0 | 66.0s |
| `INT26_SP_NA26_ZFREE` (`j=1..26 x 10s x NA26 ZFREE`) | 6,760 | 6,760 | 100.00% | 0 | 0 | 54.9s |
| `INT26_SP_B274_CORE10` (`j=1..26 x 10s x NC194+NEW80`) | 71,240 | 71,240 | 100.00% | 0 | 0 | 181.2s |
| `EXT56_SP_NA26_PLAIN` (`j=27..82 x all zr s x NA26`) | 24,986 | 24,986 | 100.00% | 0 | 0 | 54.1s |
| `EXT56_SP_NA26_PRE` (`j=27..82 x all zr s x NA26 PRE`) | 24,986 | 24,986 | 100.00% | 0 | 0 | 58.4s |
| `EXT56_SP_NA26_ZFREE` (`j=27..82 x up-to-10s x NA26 ZFREE`) | 13,520 | 13,520 | 100.00% | 0 | 0 | 73.1s |
| `EXT56_SP_B274_TOP5S` (`j=27..82 x top-5s x NC194+NEW80`) | 76,720 | 76,720 | 100.00% | 0 | 0 | 162.5s |
| **Grand Total** | **258,772** | **258,772** | **100.0000%** | **0** | **0** | **731.7s** |

## 4. Conclusion & Scope Boundary
Combined with prior `j_sp = 0` sweeps and `N1759` (universal affine closure), **every single one of the `83` possible Space slot positions `j_sp in [0..82]`** is `100.0000%` excluded (`0` CAP) across all `43/43` `CAT43` shuffles (Plain, `PRE-STEP`, and Format-Free `ZFREE`) and `274` non-affine `NC194+NEW80` shuffles for standard 2-Class `R^s / B` decks. Reopen for multi-slot delimiters (`N1772`), non-contiguous letter blocks, `OMIT_PREV`, or arbitrary unstructured `B`.
