# N1338 — Isomorph-Coupled `D3-C` (`swap(p, (p+d)%83) o R^s`) Refinement & All-`83!`-`B` Intra-Block Stride Exclusion Theorem

## 1. Isomorph-Coupled + `p_1`-Branched `D3-C` (`swap(p, (p+d)%83) o R^s`, Arbitrary `P_0 in S_83`)
Extends `N1336`'s alignment-free `D3-C` iterative 1-card forward-backward propagation by coupling plaintext-equality ties across the `7` confirmed isomorphs (`H1`, `W1S`, `E4E5`, `E4W4`, `H5`, `B1`, `B2`) and literal openings, followed by exact `p_1 in 0..26` branching + per-step singleton elimination (`test_d3c_with_isomorphs.py`, `test_d3c_iso_p1_refine.py`).
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Mandatory Planted Calibrations (`d=53, s=14, K=27`):** `ISO SWAP_THEN_ROT ok=1`, `ISO ROT_THEN_SWAP ok=1`, `ISO P1-BRANCH ok=1`.
- **Results (`27,224` `(d, s, K, order)` pairs, `157.2s`):**
  - `D3C_ISO_SWAP_ROT K=27` (base): `6,450 / 6,806` (`94.77%`) `NO`, `356` survivors (`164` `lag=1`-safe) (`13.69s`).
  - `D3C_ISO_P1_REFINED K=27` (`p_1 in 0..26` branching on the `356` survivors): **`6,594 / 6,806` (`96.89%`) `NO`**, **`212` survivors (`96` `lag=1`-safe)** (`32.48s`).
  - `D3C_ISO_SWAP_ROT K=37`: `2,986 / 6,806` `NO`, `3,820` survivors (`50.34s`).
  - `D3C_ISO_ROT_SWAP K=27`: `2,650 / 6,806` `NO`, `4,156` survivors (`32.85s`).
  - `D3C_ISO_ROT_SWAP K=37`: `932 / 6,806` `NO`, `5,874` survivors (`27.85s`).

## 2. Exact All-`83!`-`B`-Independent Stride Exclusion Theorem (2-Class `{letter -> R^s, space -> B}` XGAK)
For **ANY** arbitrary space permutation `B in S_83` (all `83!` permutations!) and **ANY** arbitrary `P_0 in S_83` under Plain 2-Class `{letter -> R^s, space -> B}`:
- In any literal-resynced differing block (`E1[33:37) != W1[33:37)` and `E4[21:25) != E5[21:25)`), two distinct letters at the same position must both be non-space letters, so `B` cannot fire inside the block and `P_A(t) = P_B(t) = P_start o R^{(t-start)*s}`.
- Observed exact `lag = 2` cross-panel symbol collisions inside two independent differing blocks:
  - `W1[34] == E1[36] == 26` (`lag = 2`)
  - `E4[22] == E5[24] == 44` (`lag = 2`)
- Both independently force `(-2 * s) mod 83 in [-(K-2) .. +(K-2)]`:
  - At **Plain `K = 27`**: unconditionally excludes **`32 / 82` strides `s in {13..28, 55..70}`** (incl. `s = 14, 27, 28, 55, 56, 69`) for **ALL `83!` `B` and ALL `83!` `P_0`**. Combined with `lag = 1 = 0` inside words (`s in [27..56]`), only **`26` strides `s in [29..54]`** remain viable for ANY arbitrary `B in S_83`!
  - At **Plain `K = 37`**: unconditionally excludes **`12 / 82` strides `s in {18..23, 60..65}`** for all `83!` `B` and `P_0`.

## Scope Boundary
Refines `D3-C SWAP_THEN_ROT K=27` to `96.89% NO` under the stated `7` isomorph + literal-prefix plaintext ties (leaving `212` survivors, `96` `lag=1`-safe). The all-`83!`-`B` stride theorem applies strictly to Plain 2-Class `{letter -> R^s, space -> B}` (not `OMIT_PREV`, where `c = P[p]` omits `prev_c` by `1` slot, expanding `[-25..+25]` to `[-26..+26]`, nor multi-space classes).
