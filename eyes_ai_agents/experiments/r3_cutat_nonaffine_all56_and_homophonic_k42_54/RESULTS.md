# First-Ever Homophonic `2x` (`K=45, 53, 54`, Beyond `K=41` Ceiling, ALL `82` Strides incl. Unit Strides `s=1..5`) & Zero-Stutter `Cut-at-Used-Card(a)` 1-Card Saturation Benchmark (`N1776`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Part 1 — Zero-Stutter `Cut-at-Used-Card(a)` (`U_let(p) = R^{(p+a) mod 83}, U_sp = B`) 1-Card Saturation Benchmark:**
  - Tested ALL `26` non-affine `CAT43` × ALL `56` `a in [1..56]` (`1,456` rules) + `NEW80` × `10` `a` (`800` rules) using our Singleton-Exclusivity Shared-$P_0$ `W1[1:96) + E2[1:106)` solver (`cap=500k`).
  - Result: `0 / 2,256` NO (`2,208` coarse 1-card `cSAT`, `48` CAP) — cleanly confirming that because `step_other_cutat` blurs non-emitted cards by 26 slots per step (saturating all 83 slots in 3 steps), zero-stutter `Cut-at-Used-Card(a)` on non-affine `B`s requires a **pairwise-difference** (`x_{t+1} - x_t = p_{t+1} + a mod 83`) solver rather than 1-card position tracking!
- **Part 2 — First-Ever Homophonic `2x` Deck Ciphers Beyond the `K=41` Ceiling (`K=45, 53, 54`):**
  - Removes the strict `(H + s) cap H == empty` constraint (since a `2x` homophonic encoder dynamically avoids `c_t == c_{t-1}` using two slots per letter!), enabling **ALL `82` nonzero strides `s in [1..82]` including unit strides `s = 1, 2, 3, 4, 5`**!
  - Tested on Cluster-1 exact 4-map solver (`arbitrary P_0 in S_83`, `no_adj=True, max_wlen=12`, zero `d=0,3,8` pinning, `cap=200k`):
    - `HOM_K45_ALL82S_NA26`: `L = [1..44], sp = {0}` × all `82` `s` × `NA26` (`2,132` rules)
    - `HOM_K53_ALL82S_NA26`: `L = [1..52]` (2x all 26 letters), `sp = {0}` × all `82` `s` × `NA26` (`2,132` rules)
    - `HOM_K54_2SP_ALL82_NA`: `L = [1..26] U [28..53]`, `sp = {0, 27}` (2x all 26 letters + 2 homophonic Spaces) × all `82` `s` × `NA26` (`2,132` rules)
    - `HOM_K53_20S_NEW80`: `K=53` × `20` strides (incl. `s=1..5`) × `NEW80` (`1,600` rules)
    - (Sequential `HOM_K53_ALL82_NA_PRE` tail cancelled after `HOM_K53_20S_NEW80` to avoid burning ~17 min on ~98% CAPs.)
- **Script:** `scratch/r3_cutat_nonaffine_all56_and_homophonic_k42_54.py`.

## 2. Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1` | `Cut-at-Used-Card(a=41), MONGEAN_0` | `status = 1` (**PASS**) |
| `CALIB2` | `Cut-at-Used-Card(a=1), KLONDIKE_p1` (minimal offset) | `status = 1` (**PASS**) |
| `CALIB3` | `Homophonic 2x K=53` at **UNIT STRIDE `s=1`**, `MONGEAN_0` | `status = 1` (**PASS**) |
| `CALIB4` | `Homophonic 2x K=54` (`2` Spaces `{0, 27}`) at `s=2`, `KLONDIKE_p1` | `status = 1` (**PASS**) |

## 3. Exact Results
| Block | Rules | Exact `NO` | `% NO` | `SAT` / `cSAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `CUTAT_ALL56_NA26` (1-card coarse benchmark) | 1,456 | 0 | 0.00% | 1,447 (`cSAT`) | 9 | 55.3s |
| `CUTAT_10A_NEW80` (1-card coarse benchmark) | 800 | 0 | 0.00% | 761 (`cSAT`) | 39 | 4.1s |
| `HOM_K45_ALL82S_NA26` (`K=45, s=1..82, NA26`) | 2,132 | 699 | 32.79% | **0** | 1,433 | 110.1s |
| `HOM_K53_ALL82S_NA26` (`K=53, s=1..82, NA26`) | 2,132 | 30 | 1.41% | **0** | 2,102 | 125.4s |
| `HOM_K54_2SP_ALL82_NA` (`K=54, 2 Sp, s=1..82, NA26`) | 2,132 | 0 | 0.00% | **0** | 2,132 | 154.9s |
| `HOM_K53_20S_NEW80` (`K=53, 20s, NEW80`) | 1,600 | 51 | 3.19% | **0** | 1,549 | 102.0s |
| **Homophonic `2x` Subtotal** | **7,996** | **780** | **9.75%** | **0** | **7,216** | **492.4s** |

## 4. Scope Boundary
Zero `SAT` across all `7,996` Homophonic `2x` (`K=45, 53, 54`) rules (`780` exact `NO`, `7,216` CAP/UNKNOWN at `cap=200k` due to `52/83 = 63%` per-step mask width). Reopen non-affine zero-stutter `Cut-at-Used-Card(a)` with a pairwise-difference solver, and reopen the `7,216` Homophonic `2x` CAPs with higher budget or tighter `d=0,3,8` pinning.
