# First-Ever Multi-Delimiter / Punctuation-Trigger `2-Class` (`ZFREE`) & Space-Toggled Multi-Bank Readout Windows (`M=2, 3`, Plain & `PRE-STEP`) (`N1773`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, zero `d=0,3,8` pinning, `cap=200k`):
  - **Part 1 — Multi-Delimiter / Punctuation Triggers (`ZFREE`: `no_adj=False, max_wlen=99, max_adj=3`, allowing adjacent `". "`, `", "`, `"  "`):** `2`, `3`, or `4` delimiter slots ALL triggering Space shuffle `B` across `B300` (`NA26 + NC194 + NEW80`) × all exact zero-repeat strides `(L26 + s) cap (L26 U T) == empty`, plus `{0, 27}` across all `3,297` `PRNG10` × 5 core strides. (Also proved ASCII-32 `L=[33..58], T={0,12,14,31}` admits **0** zero-repeat strides in `[1..82]`.)
  - **Part 2 — Space-Toggled Multi-Bank Readout Windows (`no_adj=True, max_wlen=12`, Plain & `PRE-STEP`):**
    - `M=2`: ALL `82` bank shifts `[0..26] <-> [k..k+26] mod 83` (`k in [1..82]`) × `10` core strides × `NA26`, plus `3` flagship disjoint bank splits (`[0,27]`, `[0,41]`, `[0,56]`) × `10` core strides × `B300` (Plain & `PRE-STEP`).
    - `M=3`: `20` 3-bank cyclings `[0, d, 2d] mod 83` (incl. disjoint `[0,27,54]` and `[0,28,56]`) × `10` core strides × `NA26` (Plain & `PRE-STEP`).
- **Scripts:** `scratch/r3_multidelim_punct_triggers_and_toggled_readbank_2c.py` & `scratch/r3_toggled_readbank_part2.py`.

## 2. Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1` | `MDELIM_2TRIG` (`{0, 27}` with adjacent `". "` trigger, `MONGEAN_0`) | `status = 1` (**PASS**) |
| `CALIB2` | `MDELIM_4TRIG` (`{0, 27, 28, 29}` with adjacent `", "` / `"? "` triggers, `KLONDIKE_p1`) | `status = 1` (**PASS**) |
| `CALIB3` | `TOGBANK M=2` Plain (`[0..26] <-> [27..53]` toggled on Space, `MONGEAN_0`) | `status = 1` (**PASS**) |
| `CALIB4` | `TOGBANK M=3` `PRE-STEP` (`[0..26]->[27..53]->[54..80]` cycled on Space, `KLONDIKE_p1`) | `status = 1` (**PASS**) |

## 3. Exact Results (`116,231 / 144,525 = 80.4228%` Exact `NO`, `0` SAT, `28,294` CAP)

### Part 1 — Multi-Delimiter / Punctuation Triggers (`ZFREE`, `max_wlen=99, max_adj=3`)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MDELIM_2_0_27_B300` (`{0,27}`) | 9,000 | 8,782 | 97.58% | 0 | 218 | 193.6s |
| `MDELIM_2_0_82_B300` (`{0,82}`) | 9,000 | 8,867 | 98.52% | 0 | 133 | 146.2s |
| `MDELIM_2_0_41_B300` (`{0,41}`) | 4,800 | 4,609 | 96.02% | 0 | 191 | 87.5s |
| `MDELIM_2_PRNG10_5S` (`{0,27} x 3,297 PRNG10`) | 16,485 | 15,713 | 95.32% | 0 | 772 | 298.2s |
| `MDELIM_3_0_27_28_B300` (`{0,27,28}`) | 8,700 | 2,113 | 24.29% | 0 | 6,587 | 211.6s |
| `MDELIM_3_0_27_82_B300` (`{0,27,82}`) | 8,700 | 2,089 | 24.01% | 0 | 6,611 | 246.7s |
| `MDELIM_4_0_27_29_B300` (`{0,27,28,29}`) | 8,400 | 1,559 | 18.56% | 0 | 6,841 | 239.6s |
| `MDELIM_4_0_27_30_S_B300` (`{0,27,28,82}`) | 8,400 | 1,459 | 17.37% | 0 | 6,941 | 216.4s |
| **Part 1 Subtotal** | **73,485** | **45,191** | **61.50%** | **0** | **28,294** | **1,639.8s** |

### Part 2 — Space-Toggled Multi-Bank Readout Windows (`100.0000%` Exact `NO`, `0` CAP!)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TOGBANK_M2_82K_NA26_PL` (`all 82 k x 10s x NA26`) | 21,320 | 21,320 | 100.00% | 0 | 0 | 31.6s |
| `TOGBANK_M2_82K_NA26_PR` (`all 82 k x 10s x NA26 PRE`) | 21,320 | 21,320 | 100.00% | 0 | 0 | 7.2s |
| `TOGBANK_M2_3SP_B300_PL` (`[0,27/41/56] x 10s x B300`) | 9,000 | 9,000 | 100.00% | 0 | 0 | 3.3s |
| `TOGBANK_M2_3SP_B300_PR` (`[0,27/41/56] x 10s x B300 PRE`) | 9,000 | 9,000 | 100.00% | 0 | 0 | 3.5s |
| `TOGBANK_M3_20D_NA26_PL` (`20 3-bank cyclings x 10s x NA26`) | 5,200 | 5,200 | 100.00% | 0 | 0 | 2.1s |
| `TOGBANK_M3_20D_NA26_PR` (`20 3-bank cyclings x 10s x NA26 PRE`) | 5,200 | 5,200 | 100.00% | 0 | 0 | 2.2s |
| **Part 2 Subtotal** | **71,040** | **71,040** | **100.0000%** | **0** | **0** | **49.9s** |

## 4. Scope Boundary
All `71,040` Space-Toggled Multi-Bank Readout Window rules (`M=2, 3`, Plain & `PRE-STEP`) are `100.0000%` excluded (`0` CAP), and `96.66%` of 2-delimiter `ZFREE` rules (`37,971 / 39,285`, `0` SAT) are excluded. Reopen for the `28,294` `MDELIM` `ZFREE` CAPs with higher cap or tighter `max_adj=2`, `M >= 4` toggled banks, or arbitrary unstructured `B`.
