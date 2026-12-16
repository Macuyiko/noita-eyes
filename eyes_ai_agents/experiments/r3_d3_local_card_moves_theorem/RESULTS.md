# N1336 — Alignment-Free, `P_0`-Independent Exact Exclusions of Petri `D3` Local Plaintext-Indexed Single-Card Deck Moves (`D3-A`, `D3-B`, `D3-C`)

## Motivation
Motivated by Petri Purho's hand-written deck-removal idiom in [RS02_creator_code_other.md](../../docs/RS02_creator_code_other.md) (`D3` / `F10`: `deck[r] = deck[last]; pop_back()`, plus Move-to-Slot-`X` and relative-offset `swap(p, (p+d)%83)` composed with cyclic rotation `R^s`). Unlike `n`-Class XGAK, single-card moves `P_{t+1} = P_t o U(p_t)` are exact right-actions that naturally produce deranged bijective isomorphs and high single-character `E4/E5` literal re-sync rates (~80–97%) without any space trigger `B`.

## Exact `P_0`-Independent, Alignment-Free Results (Zero Isomorph / Plaintext Assumptions!)
Using ONLY `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`): all `83` symbols occur, `lag = 1` repeats = `0 / 1,018`, and **`78 / 82`** distinct first-repeat lags `k in 1..82` occur in the body (`missing: {1, 37, 69, 74}`).

### 1. `D3-A`: `swap(p_t, X) o U_0` & `U_0 o swap(p_t, X)` (ANY `83`-cycle `U_0` in `S_83`, ANY `X in 0..82`, ANY `P_0 in S_83`)
- When card `c` is emitted at `p_t`, `swap(p_t, X)` places `c` at fixed slot `X` independent of `p_t`; under any `83`-cycle `U_0` (including all `82` shifts `R^s`), `c` visits `U_0^{-1}(X), ..., U_0^{-82}(X)` without returning to `X` for `k < 83`, so intermediate swaps cannot move `c` before re-emission.
- Therefore every first-repeat lag `k in 1..82` forces `p_{t+k} = U_0^{-k}(X)`. The `78` observed distinct first-repeat lags prove **`|Alphabet| >= 78`** (minimum circular span **`>= 80`** for `U_0 = R^s`).
- **Planted Calibration:** `10,000`-step planted `D3-A (X=82, s=14, K=27)` produced exactly `27 <= 27` distinct lags (`PASS`).
- **Result:** **100.000% mathematically impossible** for all `82! x 83 x 2` `(U_0, X, order)` rules (incl. all `13,612` `(R^s, X)` pairs) at all `K <= 77`.

### 2. `D3-B`: `pop(p_t) -> X o R^s` (Move-to-Slot-`X`, incl. Move-to-Back `X=82` & Move-to-Front `X=0`, ALL `6,889` `(X, s)` pairs, ANY `P_0 in S_83`)
- Combining exact `83`-slot orbit reachability, strict `lag = 1` exclusion (`(X - s) mod 83 >= K`), and exact reachable-position propagation across all `78` observed first-repeat lags:
  - **`K = 27`, `K = 37`, `K = 42`:** **`0 / 6,889` (`100.000%` impossible!)**. (Sole 78-lag survivor `(X=81, s=82)` freezes slots `K..81`, emitting at most `K+1 <= 43 < 83` symbols.)
  - **`K = 48` & `K = 52`:** **`6,885 / 6,889` (`99.94%` impossible)** (`4` narrow half-shift `s in {41, 42}` survivors).
- **Planted Calibration:** `10,000`-step planted `D3-B (X=82, s=14, K=27)` confirmed `lag=2, 3` strictly absent (`PASS`).

### 3. `D3-C`: `swap(p_t, (p_t + d) % 83) o R^s` & `R^s o swap(p_t, (p_t + d) % 83)` (ALL `6,806` `(d, s)` pairs, ANY `P_0 in S_83`)
- Exact 1-card sound iterative forward-backward domain propagation across all `9` panel bodies (shared `P_1` at `pos 1`) + fixed-point singleton elimination + `83`-slot augmenting-path bipartite matching (`test_d3c_exact_iter.py`).
- **Planted Calibrations (`d=53, s=14, K=27`):** `SWAP_THEN_ROT ok=1`, `ROT_THEN_SWAP ok=1`.
- **Real-Corpus Results (`27,224` `(d, s, K, order)` rules, `96.69s`):**
  - `D3C_SWAP_THEN_ROT K=27`: **`5,890 / 6,806` (`86.54%`) `NO`**, `916` survivors (`528` `lag=1`-safe with `(d-s) mod 83 in [27..56]`) (`10.12s`).
  - `D3C_SWAP_THEN_ROT K=37`: **`2,440 / 6,806` `NO`**, `4,366` survivors (`31.64s`).
  - `D3C_ROT_THEN_SWAP K=27`: **`2,404 / 6,806` `NO`**, `4,402` survivors (`32.10s`).
  - `D3C_ROT_THEN_SWAP K=37`: **`872 / 6,806` `NO`**, `5,934` survivors (`22.83s`).

## Scope Boundary
Unconditionally excludes `D3-A` (`K <= 77`), `D3-B` (`K <= 42`, all `6,889` pairs), and the `11,606` proven-`NO` `D3-C` pairs for ALL arbitrary `P_0 in S_83` with zero alignment or plaintext assumptions. Reopen for the `916` remaining `D3-C SWAP_THEN_ROT K=27` survivors (via isomorph/2-card constraints), `D3-C ROT_THEN_SWAP`, or non-`83`-cycle `U_0`.
