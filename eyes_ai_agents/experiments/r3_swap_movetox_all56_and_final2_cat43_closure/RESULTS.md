# Singleton-Exclusivity Closure of `CAT43` `Swap(p, 82) s=0 PILES_9_REV` & First-Ever All-56 Reserve-Slot `Swap(p, X)` and `Move-to-X(p)` (`X in [27..82]`) Plaintext-Indexed 26-Operation Deck Ciphers (`N1775`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5 + W1S + H1 + H6` bijection intersection; ZERO header or stutter assumptions; `K=27, no_adj=True, max_wlen=12`), upgraded with **exact iterative singleton-exclusivity propagation (`prop_singletons`)** and backtrack-safe one-way `intersect_rhs`:
  - **Part 1:** Re-test the final `2` `N1754` `CAT43` `Swap(p, X)` CAPs (`X=82` and `X=27`, `s=0`, `PILES_9_REV`, `cap=40M`).
  - **Part 2:** First-ever ALL-`56` reserve-slot **`Swap(p, X)`** (`X in [27..82]`, `s in {0, 27, 28, 30, 41}`) across `NA26` non-affine `CAT43` (`7,280` rules) and `10` reserve slots × `3` strides across `NEW80` (`2,400` rules, `cap=500k`).
  - **Part 3:** First-ever ALL-`56` reserve-slot **`Move-to-X(p)`** (`MTX`: remove used card at `p in [1..26]`, shift `[p+1..X]` left by 1, insert used card at `X in [27..82]`, leaving `[X+1..82]` fixed; covers minimal-distance zero-repeat `X=27` through full Move-to-Back `X=82`) across `NA26` (`7,280` rules) and `NEW80` (`2,400` rules, `cap=500k`), followed by an independent **9-panel `prop_singletons` audit** of all `90` `W1/E2` coarse survivors.
- **Scripts:** `scratch/r3_swap_movetox_all56_and_final2_cat43_closure.py` & `scratch/r3_audit_90_mtx_and_final1_swp_all9.py`.

## 2. Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1` | `Swap(p, 82), s=0, PILES_9_REV` | `status = 1` (**PASS**) |
| `CALIB2` | `Swap(p, 41), s=28, MONGEAN_0` | `status = 1` (**PASS**) |
| `CALIB3` | Pure `Move-to-27(p), s=0, KLONDIKE_p1` (zero-rotation minimal zero-repeat!) | `status = 1` (**PASS**) |
| `CALIB4` | `Move-to-55(p), s=30, MONGEAN_0` | `status = 1` (**PASS**) |

## 3. Exact Results

### Part 1 — Final 2 `N1754` `CAT43` `Swap(p, X)` CAPs
- **`SWP X=82, s=0, PILES_9_REV`:** **EXACT `NO` (`status = 0`) in `6.4s`** (previously `CAP` at `80M` in `N1754`!).
- **`SWP X=27, s=0, PILES_9_REV`:** `CAP` (`status = 2`) at `40M` (and `cSAT` on individual single panels) — now the **SOLE** remaining open rule out of all `17,845` `CAT43` Reserve-Queue & `Swap(p, X)` rules (`0` `cSAT` across all `17,845`!).

### Parts 2 & 3 — All-56 Reserve-Slot `Swap(p, X)` & `Move-to-X(p)` (`19,360` Rules)
| Block | Rules | Exact `NO` | `% NO` | `cSAT` (1-Card Coarse) | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `SWP_ALL56_5S_NA26` (`X=27..82 x 5s x NA26`) | 7,280 | 6,559 | 90.10% | **0** | 721 | 51.9s |
| `SWP_10X_S0_NEW80` (`10 X x 3s x NEW80`) | 2,400 | 2,129 | 88.71% | **0** | 271 | 6.6s |
| `MTX_ALL56_5S_NA26` (`X=27..82 x 5s x NA26`) | 7,280 | 4,498 (+32 9P) | 62.23% | 87 -> **16** (9P) | 2,695 (+41 9P) | 92.0s |
| `MTX_10X_3S_NEW80` (`10 X x 3s x NEW80`) | 2,400 | 1,867 | 77.79% | 3 -> **1** (9P) | 530 | 19.9s |
| **Combined (after 9P audit)** | **19,360** | **15,085** | **77.92%** | **17** (`0` at `s=0`!) | **4,258** | **436.8s** |

- **Zero `cSAT` across ALL `9,680` `Swap(p, X)` rules** (`8,688` exact `NO`, `992` `CAP`)!
- **Zero `cSAT` across ALL `2,256` Pure `s=0` `Move-to-X(p)` rules** (`X in [27..82]`)!
- Of the `90` `MTX` `W1/E2` coarse survivors (`s in {27, 28, 30, 41}, X in [31..54]`), the 9-panel `prop_singletons` audit killed `32`, capped `41`, and left **`17` 1-card coarse `9P_cSAT`** (`MONGEAN_0/1`, `PILES_3/4/5/6/8`, `JOSEPHUS_3`, `FEIST3I_7_9_5` — expected over-approximation leaks from 1-bit domain smearing across `[1..25]`, NOT full-$p_t$ witnesses).

## 4. Scope Boundary
Reopen for the `17` coarse `MTX` `9P_cSAT` rules with an exact full-$p_t$ / Cluster-2 coupled check, the sole remaining `CAT43` `SWP X=27 s=0 PILES_9_REV` CAP, `CAP` rules at higher budget, `no_adj=False`, `K != 27`, or arbitrary unstructured `B`.
