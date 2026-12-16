# N776: R-B Homophone Closure Under H1/H3/H5/E1-E2 and Full Re-Sync Horizon Audit

## Summary
Deterministic equivalence-closure and horizon audit on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; retrospective):

1. **Equivalence closure of `N775` `R-B` homophone classes under `H5`, `H5_E1`, `H1`, and `H3` (`Hypothesis C1`):**
   - `RB_only`: `65` classes, largest `3` (`[3,3,3,3,3,3,2,2,2,2]`).
   - `RB_plus_H5_H5E1` (`W1[29:57)->E2[34:62)` and `E1[29:50)->E2[34:55)`): `61` classes, largest `4` (`[4,3,3,3,3,3,3,2,2,2]`).
   - `RB_plus_H5_H5E1_H1` (adding `E2[39:71)->E2[74:106)`): **collapses to `28` classes with largest class size `55`** (`[55, 2, 1, ...]`).
   - `RB_plus_all_H5_H5E1_H1_H3` (adding `E4[68:102)->W4[71:105)`): **collapses to `14` classes with largest class size `70`** (`[70, 1, ...]`).
   - **`H5_H5E1_H1_H3_no_RB` (zero `R-B` burst pairs; ONLY the single forced bridge `(16, 19)` from `W1[34]=26 -> E2[39]=16` vs `E1[36]=26 -> E2[41]=19`):** **already collapses to `22` classes with largest class size `62`** (`[62, 1, ...]`).

2. **Full-panel aligned-index literal horizon beyond `pos 50` / `43` / `21`:**
   - `E1` vs `W1` at `pos >= 50`: `max_len = 1` (`[55,56), [86,87), [97,98)`), inside `N770` control range `[0, 2]`.
   - `E4` vs `E5` at `pos >= 43`: `max_len = 0` (`[]`), inside `N770` control range `[0, 1]`.
   - `E4` vs `W4` at `pos >= 21`: `max_len = 1` (`[24,25), [63,64)`).

## Conclusions
1. **Static class-equivariance (`C1`) cannot simultaneously treat both `E1[29:50)` and `W1[29:50)` as homophone-equivalent encryptions of `E2[34:55)` alongside `H1` and `H3`:** even a single shared bridge `(16, 19)` from `z=26` collapses `62/83` symbols into one equivalence class (`70/83` with `R-B`).
2. **All index-aligned literal agreement across `(E1, W1)` and `(E4, E5)` is strictly confined to the early prefixes `[1:50)` and `[1:43)`**, dropping to chance `max_len <= 1` immediately afterward.

## Scope and Limitations
- `C1` tests static symbol-class preservation (`u ~ v => phi(u) ~ phi(v)`); state-dependent slot homophony (`G3c`) where card labels move between positions `34` and `36`, or treating `E1[33:37)` vs `W1[33:37)` as genuinely distinct plaintext (not homophones of `E2[38:42)`), is not excluded by this closure.

## Verification
- Independent BFS component checker (`check.py`, without importing `run.py`): verifies all input/control/plan/code hashes, recomputes all 5 closures by BFS, and verifies every late aligned-run coordinate against `data/corpus.json`.
- Commands:
  - `uv run --no-project python -B experiments/rb_isomorph_closure/run.py`
  - `uv run --no-project python -B experiments/rb_isomorph_closure/check.py`
