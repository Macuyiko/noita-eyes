# N773: Bounded-Cooldown Equivariant Deck Fingerprint and Periodic Component-Count Check

## Summary
Deterministic periodic phase-count audit on `data/corpus.json` (`d <= 40` surviving `H1+H3+H5` in `N772`) and synthetic generative evaluation of `G3b`: an equivariant `emit-before-update` MTF deck with bounded `k`-step output cooldown (`k in {1, 2, 3}`, 37-char `a-z0-9 ` alphabet, 2–3 homophone slots per symbol, 16 seeds `773000..773015` per `k`; no target key fitting).

1. **Surviving Periodic Substitutions `c_t = S_{t mod d}(p_t)` (`d <= 40` under `H1+H3+H5`):**
   - `d = 11`: `max_syms_in_a_phase = 56` (`min = 46`, `total_phase_sym_pairs = 557`, `merged_roots = 463`).
   - `d = 12`: `max_syms_in_a_phase = 55` (`min = 45`).
   - `d = 14`: `max_syms_in_a_phase = 49` (`min = 40`).
   - `d = 17`: `max_syms_in_a_phase = 44`; `d = 18`: `42`; `d = 21`: `39`.
   - Only **`d >= 22`** drops `max_syms_in_a_phase` to `<= 36` (`d = 22, 23` have `36`), at the cost of `>= 22` independent 83-entry tables (`>= 814` free parameters across `1,036` symbols).

2. **Bounded-Cooldown Equivariant Deck `G3b` (`k = 1, 2, 3`):**
   - `cooldown_k1`: `mean_ic_34 = 0.010115`, median lags `(0, 0, 3, 5)`, `max_R_range = [2, 16]` (hitting `R >= 7` on planted `E4/W4` `+3` and `W1/E2` `+5` segments on most seeds, e.g. `773000..773004, 773006, 773007`), `resync_cells_range = [0, 84]`.
   - `cooldown_k2`: `mean_ic_34 = 0.010005`, median lags `(0, 0, 3, 6)`, `max_R_range = [2, 16]`, `resync_cells_range = [0, 84]`.
   - `cooldown_k3`: `mean_ic_34 = 0.009621`, median lags `(0, 0, 0, 6)`, `max_R_range = [2, 16]`, `resync_cells_range = [0, 84]`.
   - Unlike `G1`, `G2`, and infinite-history `G3`, bounded `k`-step cooldown inside an `emit-before-update` deck simultaneously achieves flat local IC (`~0.010` vs actual `0.0117`) and high deranged `max_R >= 7` across conjugate `+3`/`+5` passages. However, moving `p0 = slots[0]` to the front (`MTF`) traps high-frequency symbols in short 2–4 cycles (producing extreme lag variance across seeds, e.g., `lag 2 = 30` or `lag 3 = 34` or `lag 4 = 48` on individual seeds rather than smooth `(0, 5, 9, 26)`), and `E1/W1` re-sync only triggers strongly when bursts share `U(p_t)` or happen to coincide.

## Scope and Limitations
- Generative fingerprint calibration only on synthetic 37-char corpora; no `data/corpus.json` key recovery or plaintext claim.
- Periodic alphabet lower bounds (`max_syms_in_a_phase`) assume injective `S_r` per phase `r mod d` and equal inputs across `H1+H3+H5`.

## Verification
- Independent checker (`check.py`, without importing `run.py`): independently recomputes all BFS component counts and per-phase symbol maxima for all surviving `d <= 40`, verifies all `3 x 16 = 48` `G3b` outputs have `lag 1 = 0`, and verifies all input/helper/plan/code hashes.
- Commands:
  - `uv run --no-project python -B experiments/bounded_cooldown_and_periodic_check/run.py`
  - `uv run --no-project python -B experiments/bounded_cooldown_and_periodic_check/check.py`
