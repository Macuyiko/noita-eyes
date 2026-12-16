# N772: Arbitrary-Period Substitution (d=1..137) and Arbitrary-Set Permutation Clock Audit

## Summary
Exhaustive, solver-free audit on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; all data previously exposed) testing the two non-`Z/83Z` position-keyed families that naturally preserve `E1/W1` and `E4/E5` post-divergence literal re-syncs and flat 34-cell IC (`0.011658`):

1. **General Periodic Substitution `c_t = S_{t mod d}(p_t)` for ALL `d = 1..137` (arbitrary injective phase permutations `S_0..S_{d-1}`, no alphabet cap):**
   - `H3` (`E4[68:102)~W4[71:105)`), `H5` (`W1[29:57)~E2[34:62)`), and `H1` (`E2[39:71)~E2[74:106)`) each individually retain 132/137 periods (`H3` excludes `1,2,3,6,9`; `H5` excludes `1,2,3,5,10`; `H1` excludes `1,2,5,7,35`).
   - **`H3+H5` (the two `R=7` windows alone):** retains **128/137** periods, excluding `1..6, 8, 9, 10` (`d = 7` survives `H3+H5`).
   - **`H1+H3+H5` (no `H2`):** retains **116/137** periods, excluding `1..10, 13, 15, 16, 19, 20, 30, 35, 38, 40, 43, 45` (eliminating `N263`'s `10, 15, 16` survivors). Shortest surviving periods are `11, 12, 14, 17, 18, 21..`.
   - **`H1+H2+H3+H5`:** retains **110/137** periods (`14, 17, 21..`).

2. **Arbitrary-Set Permutation Clock `c_t = g^t(S_0(p_t))` (for ANY bijection `g` on ANY set `X`, multi-cycle or infinite allowed):**
   - Under `c_t = g^t(S_0(p_t))` (which forces `beta_E4 = beta_W4` and `beta_W1 = beta_E2` from their literal common prefixes `[1:21)` and `[1:25)`), `H3` realizes `g^3` and `H5` realizes `g^5`.
   - **`H3+H5` ALONE is INCOMPATIBLE (`false`)** via an exact 4-edge commutation certificate at `x = 63`:
     - `g^3(g^{-5}(63))`: `H5[17]` inverse `63 -> 13` (`g^{-5}`), `H3[33]` `13 -> 60` (`g^3`) => `g^{-2}(63) = 60`.
     - `g^{-5}(g^3(63))`: `H3[12]` `63 -> 31` (`g^3`), `H5[20]` inverse `31 -> 49` (`g^{-5}`) => `g^{-2}(63) = 49`.
     - `60 = 49` contradiction holds on **any** carrier set `X`, regardless of `g`'s cycle structure, alphabet size, or `S_0`, without requiring `H1` or `H2`.
   - `H1+H3+H5` is likewise incompatible (4-edge `exp = -40` conflict on `78`: `43 = 40`).

## Scope and Limitations
- Periodic exclusions assume injective `S_r` per phase `r mod d` and equal-input pairs in the selected window subsets; surviving periods (`11, 12, 14, 17..`) are necessary consistency only, not keys or compatibility with `0` adjacent doubles / language structure.
- The `c_t = g^t(S_0(p_t))` exclusion applies to any single-generator position clock with shared phase across `E4/W4` and `W1/E2` when both `H3` and `H5` represent equal inputs; input-dependent or variable-step clocks and non-shared panel phases remain outside scope.

## Verification
- Calibration: synthetic periodic corpora (`d = 7, 17, 29, 43`) all retain true period; invalid period-1 witness rejected; multi-cycle `8+11+17+47 = 83` permutation clock passes closure; 4-edge contradiction rejected.
- Independent checker (`check.py`, without importing `run.py`): independently recomputes all `8 x 137 = 1,096` periodic feasibility checks via BFS, verifies every step of the `H3+H5` and `H1+H3+H5` commutation conflict certificates directly against `data/corpus.json`, and checks input/plan/code hashes.
- Commands:
  - `uv run --no-project python -B experiments/periodic_and_group_clock_audit/run.py`
  - `uv run --no-project python -B experiments/periodic_and_group_clock_audit/check.py`
