# Two-Layer Separated-Responsibility Ciphers Wave 2 (`N2254`)

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Two-layer separated-responsibility cipher where Layer 1 is an unguarded `82`-card right-action deck (zero Layer-1 no-double restriction, arbitrary independent starting decks $(P_{1,W33}, P_{1,E38}) \in S_{82}^2$) and Layer 2 is the unique non-trivial $S_{82}$-equivariant stateful no-double outer deck `swap(outer[y], outer[82])` (`N2252`), blindly peeled from `W1[33]` ($h = W1[32]$) and `E2[39]` ($h = E2[38]$) independent of $\text{outer}_0$ and $h_0$.
- **Shifted Peeled Cluster-1 Bijections:** `W1S[1:]` (`uW[33:65) <-> uW[63:95)`), `H5[5:]` (`uW[33:56) <-> uE[38:61)`), `H6[1:]` (`uW[60:86) <-> uE[70:96)`), `H1[1:]` (`uE[39:70) <-> uE[74:105)`), with plaintext ties on `W1S[1:], H5[5:], H6[0:], H1[0:]`.
- **Upgrades:** Added sound exact union propagation (`_apply_u_p82` with precomputed `U_fwd` / `U_bwd`) for `popcnt(valid_pm) > 8` inside both the 64-bit (`K <= 63`, `K = 37`) and banked (`P5` & `TOG2`) Stage-2 propagators, yielding ~10,000x Stage-2 acceleration with exact physical deck replay.

## Mandatory Direct 2-Layer Planted Arbitrary-$(P_{1,0}, P_{2,0}) \in S_{82} \times S_{83}$ Calibrations (`4/4 PASS`)
| Calibration | Mechanism | Strict (`w12+noadj`) | Target (`w12` or `ZFREE`) | `s2` | Verdict |
|---|---|---:|---:|---:|---|
| `CALIB1_2L_2C_W12_R27` | 2-Class `(R^27, Mongean82)` + `swap(y,82)` | — | **1** (`w12+noadj`) | 55 | **PASS** |
| `CALIB2_2L_K37_SWP0_R27` | `K=37` 64-bit `Swap(p,0) o R^27` + `swap(y,82)` | 0 | **1** (`ZFREE`) | 1 | **PASS** |
| `CALIB3_2L_P5_SWP0` | Period-5 `(27,27,27,27,28)` `Swap(p,0)` + `swap(y,82)` | 0 | **1** (`ZFREE`) | 1 | **PASS** |
| `CALIB4_2L_TOG2_SWP0` | Space-Toggled 2-Bank `(27,55)` `Swap(p,0)` + `swap(y,82)` | 0 | **1** (`ZFREE`) | 1 | **PASS** |

## Exact Sweep Results (`17,734 / 17,735 = 99.9944%` exact NO, `0 TRUE_SAT`, `1 CAP`, `488.1s`)
| Slice | Scope & Regime | Rules | Exact `NO` | `%` | `TRUE_SAT` | `CAP` | `s2_refuted` | Runtime |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_2L_2C_ZR31S_B48_W12` | 2-Class `s=26..56` (incl. `s=27, 55`) x `48 B82`, `w12+noadj`, `@12M` (closes all 562 `N2252 P3` CAPs) | 1,488 | 1,488 | **100.00%** | 0 | 0 | 55,692 | `178.0s` |
| `P2_2L_2C_SINGLESWAP_ZR31_W12` | Single-swap binary `s=26..56` x `41 d`, `w12+noadj`, `@12M` (closes all 138 `N2252 P5` CAPs) | 1,271 | 1,271 | **100.00%** | 0 | 0 | 0 | `42.3s` |
| `P3_2L_ALL82_SWAP_X_ZFREE` | ALL `82/82` `Swap(p, X)` (`X=0..81`) x `4` core strides `(27,55,1,41)` x `32 B82`, `ZFREE` | 10,496 | 10,496 | **100.00%** | 0 | 0 | 127 | `79.3s` |
| `P4_2L_K37_4OPS_10S_ZFREE` | First-ever `K=37` 64-bit `{Swap(p,0/36/81), RQ82_ROT}` x `10` strides x `32 B82`, `ZFREE` | 1,280 | 1,279 | **99.92%** | 0 | 1 | 150 | `100.0s` |
| `P5A_2L_P5_4OPS_ZFREE` | First-ever Period-5 (`25` 5-step schedules x `4` ops x `16 B82`), `ZFREE` | 1,600 | 1,600 | **100.00%** | 0 | 0 | 1 | `23.3s` |
| `P5B_2L_TOG2_4OPS_ZFREE` | First-ever Space-Toggled 2-Bank (`25` stride pairs x `4` ops x `16 B82`, both `init_bank in {0,1}`), `ZFREE` | 1,600 | 1,600 | **100.00%** | 0 | 0 | 950 | `27.2s` |
| **Grand Total** | **6 Slices** | **17,735** | **17,734** | **99.9944%** | **0** | **1** | **56,920** | **`488.1s`** |

- Combined with `N2252 P6`, **ALL `81 / 81` non-zero strides x `48` `B82` = `3,888 / 3,888 (100.00%, 0 CAP)`** of 2-Class `82`-card Layer-1 + `swap(outer[y], outer[82])` Layer-2 are now completely closed under `w12+noadj` (including the exact lag-fingerprint match `s = 27` and `s = 55`).

## Revisit Conditions & Boundaries
- Conditional on exact shifted Cluster-1 bijections (`W1S[1:], H5[5:], H6[1:], H1[1:]`), plaintext equalities including `H6[0]` (`W1[59] == E2[69]`), and exact bank lock for `P5`/`TOG2`.
- The 1 `CAP` in `P4_2L_K37_4OPS_10S_ZFREE` remains strictly `UNKNOWN`.
- Relaxing `H6[0]`, `3`-Class (`Space / Class-A / Class-B`) `82`-card Layer-1, `C_82`-equivariant outer decks (`swap(y,82) o swap(y-1,y+1)` / `rev5`), and non-right-action Layer-1 ciphers remain separate open scopes.
