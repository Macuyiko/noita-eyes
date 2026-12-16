# N1049 Plan: Chart-Free (Arbitrary-P0, Arbitrary-G) Structural & Lag-Spectrum Audit of R3 Space-Trigger Ciphers

## Context and Motivation
`N1048` excluded all `408,360` affine-`P_0` keys across six compact non-affine triggers `G` and `s in 37..46`, while leaving arbitrary `P_0 in S_83` open because single-window `H5` cycle-packing was too sparse (`99.64%` survival).

Rather than jumping straight into an uncalibrated `83!` search, this experiment exploits an exact structural symmetry of `R3` (`c_t = P_t[p_t]`, `p_t in 0..K-1`, `P_{t+1} = P_t o (G if p_t == 0 else R_s)`): **the entire within-panel ciphertext repeat graph (`c_i == c_j`) is 100% invariant to the initial deck `P_0 in S_83`**, because `P_0` cancels from `P_0(W_i(p_i)) == P_0(W_j(p_j))`.

We run three fast, exact, `P_0`-free tests on `data/corpus.json` (`1,036` full / `1,027` body cells, zero-based, header-inclusive, half-open intervals; external `raw[0]`):

## Part A: Exact `P_0`-Free, `G`-Free Forced-Space Lower Bounds (`s = 1..41`, `K in {27, 37}`)
- **Theorem:** For ANY `P_0 in S_83` and ANY `G in S_83`, if `c_i == c_j` (`i < j`, within a panel body) and the circular rotation distance `d_{j-i}(s) = min(((j-i)*s) % 83, 83 - ((j-i)*s) % 83) > K - 2`, then `[i, j)` CANNOT be space-free — at least one trigger `p_t == 0` MUST lie in `[i, j)`.
- Compute the **exact minimum hitting set** (minimum forced space count across all `1,027` body cells, via exact right-endpoint greedy interval hitting) for every mirror-distinct stride `s = 1..41` at both `K = 27` (26 letters + space) and `K = 37` (letters + digits + space), without ANY plaintext-equality hypotheses.
- Also report the forced-space indicator on the two shared-burst cross-panel lag-2 repeats `W1[34] == E1[36] == 26` and `E4[22] == E5[24] == 44` (`d_2(s) > K - 2` forces a space inside the 4-cell burst if both panels share `P_t`).
- Compare against `16` planted `R3` corpora (verifying true space counts are always `>=` the forced lower bound) and against the 32 pinned `N770` controls.

## Part B: Complete `P_0`-Free Lag-1..8 Spectrum Screen Across All Universal-No-Double Strides
- `N1047` revealed that `R3a` (`s=37`) and `R3b` (`s=41`) produced `lag 2 = 11..15 > lag 3 = 4`, the exact opposite of `data/corpus.json`'s **`body lags 1..8 = [0, 5, 9, 26 (11 free), 11, 12, 12, 11]`**.
- Screen **EVERY** universal-no-double stride:
  - `K = 27`: all `15` mirror-distinct strides `s = 27..41` (`d_1(s) >= 27 > 25`),
  - `K = 37`: all `5` mirror-distinct strides `s = 37..41` (`d_1(s) >= 37 > 35`),
  across `16` fresh planted English-word corpora (`seeds 104900..104915`, random non-commuting `G`, arbitrary `P_0` canceled out), recording median & `[min, max]` of `lag 1..8`, fraction of seeds with `lag 2 <= 7`, `lag 3 in [6..14]`, and `lag 2 < lag 3`.
- **Discriminating falsifier:** Identifies which (if any!) universal-no-double strides `s` in `R3` can even generate `data/corpus.json`'s `lag 2 = 5 < lag 3 = 9 <= lag 5..8 (~11..12)` signature, completely independent of `P_0 in S_83`.

## Part C: Exact Disjoint Cyclic-Conflict Lower Bounds on `{H1, H3, H5}`
- Under a sparse-perturbation `R3` trigger `G = R_s o pi` (moving `d` slots per space), deviations from a pure cyclic order `q(y) - q(x) = D_w (mod 83)` are bounded by `d * (number of intervening spaces)`.
- Using exact `GF(83)` linear-dependence / BFS conflict extraction on `H5 + H1`, `H5 + H3`, `H1 + H3`, and `H1 + H3 + H5` (fixed-offset `D_w = delta_w` and free-offset `D_w`), compute exact edge-disjoint conflict lower bounds (minimum number of edges that MUST deviate from a common cyclic wheel `q`).

## Calibration & Independent Verification
- Calibrate Part A on 16 planted `R3` corpora (exact `forced_spaces <= actual_spaces` on 100% of panels) and tiny interval-hitting brute-force oracles (64 random interval instances).
- Calibrate Part C on synthetic cyclic + `k`-edge-corrupted graphs (`k = 1, 2, 3`).
- Independent `check.py` (no imports from `run.py`) independently verifies hashes, interval hitting sets, lag spectra on `data/corpus.json` and seed-0 planted corpora, and every `GF(83)` disjoint conflict certificate directly from `data/corpus.json`.

## Stop Rules
- Runtime budget: `< 60` seconds. No retuning or post-hoc stride/window selection.
- Retrospective structural/generative audit; no key, plaintext, or broad cipher-family exclusion claimed beyond exact stated scopes.
