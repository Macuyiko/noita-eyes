# First-Ever `3-Class` Space-Toggled Automata (`M=2`, Plain & `PRE-STEP`) & `3-Class` Period-5 Time-Clocked Arbitrary-$P_0$ Deck Ciphers (`N1777`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, exact E1-anagram-sound multiset union at `privW` & `d=4..7`, `K=27`, `no_adj=True, max_wlen=12`, bracketed `d=0,3,8` Space matching `N1516..N1765` 3-Class scope, `r0_max=5, r1_max=4`, `cap=300k`):
  - **Part 1 — `3-Class` Space-Toggled Automata (`M=2`):** State `q in {0, 1}` flips on every Space across 4 toggle modes per `(s0, s1, B)`: (1) swap strides `(s0, s1) <-> (s1, s0)`, (2) negate strides `(s0, s1) <-> (-s0, -s1)`, (3) alternate Space shuffle `B <-> B^{-1}`, (4) alternate both `B <-> B^{-1}` and `(s0, s1) <-> (s1, s0)`. Swept across `V5`, `ALPH`, `EVEN`, `ETAO` (Plain & `PRE-STEP`) × `15` core `(s0, s1)` pairs × `NA26` non-affine `CAT43`.
  - **Part 2 — `3-Class` Period-5 Time-Clocked (`t % 5`):** Unique absolute-time period $P = \gcd(5, 30, 35, 10) = 5$ automatically preserving all four Cluster-1 bijections, where `ph = t % 5` selects `(s0[ph], s1[ph])`. Swept across `174` structured 5-phase schedules (linear ramps, binary 5-bit toggles, `NOITA`/`SILMA`/`HIISI`/`SAMPO`/`KOLMI` keyword schedules) × `NA26` for `V5` and `ALPH`.
- **Script:** `scratch/r3_3c_tog2_and_3c_period5.py`.

## 2. Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`3/3` PASS)
| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1` | `3C_TOG2_B+S_PL` (`M=2` alternating `MONGEAN_0 <-> KLONDIKE_p1` & `(30,40) <-> (40,30)`, Plain) | `status = 1` (**PASS**) |
| `CALIB2` | `3C_TOG2_B+S_PRE` (`M=2` alternating `MONGEAN_0 <-> KLONDIKE_p1` & `(31,42) <-> (42,31)`, `PRE-STEP`) | `status = 1` (**PASS**) |
| `CALIB3` | `3C_PERIOD5_V5` (`t % 5` clocked linear ramp `[28..36]`/`[40..48]`, `V5`, `MONGEAN_0`) | `status = 1` (**PASS**) |

## 3. Exact Results (`9,787 / 18,408 = 53.1671%` Exact `NO`, `0` SAT, `8,621` CAP, `1,132.9s`)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3C_TOG2_V5_NA26_PL` | 1,560 | 443 | 28.40% | 0 | 1,117 | 131.3s |
| `3C_TOG2_V5_NA26_PR` (`PRE-STEP`) | 1,560 | 410 | 26.28% | 0 | 1,150 | 95.3s |
| `3C_TOG2_ALPH_NA26_PL` | 1,560 | 544 | 34.87% | 0 | 1,016 | 112.4s |
| `3C_TOG2_ALPH_NA26_PR` (`PRE-STEP`) | 1,560 | 473 | 30.32% | 0 | 1,087 | 115.3s |
| `3C_TOG2_EVEN_NA26_PL` | 1,560 | 485 | 31.09% | 0 | 1,075 | 95.2s |
| `3C_TOG2_ETAO_NA26_PL` | 1,560 | 262 | 16.79% | 0 | 1,298 | 65.4s |
| `3C_P5_V5_NA26_PL` (`174` 5-phase schedules) | 4,524 | 3,321 | 73.41% | 0 | 1,203 | 216.6s |
| `3C_P5_ALPH_NA26_PL` (`174` 5-phase schedules) | 4,524 | 3,849 | 85.08% | 0 | 675 | 206.3s |
| **Grand Total** | **18,408** | **9,787** | **53.17%** | **0** | **8,621** | **1,132.9s** |

## 4. Scope Boundary
Zero `SAT` across all `18,408` `3-Class` Space-Toggled `M=2` and `3-Class` Period-5 rules (`79.24%` exact `NO` on `3-Class` Period-5!). Reopen for the `8,621` CAPs with higher node budget, unbracketed `d=0,3,8`, `M >= 3`, `K != 27`, or arbitrary unstructured `B`.
