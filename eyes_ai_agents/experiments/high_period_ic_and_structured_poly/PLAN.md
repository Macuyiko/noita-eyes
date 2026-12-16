# N780 Plan: High-Period Column-IC Scan (d=61..137) and Slow-Outer Two-Rotor / k=2 Cooldown Fingerprints

## Context and Motivation
`N779` established that `data/corpus.json` has zero periodic column-IC spikes in `d = 2..60`, and that `TwoRotor_83tok_k1` (`c_t = L_epoch(g^t(S_0(tok_t)))`) hits flat `IC_34 = 0.011464`, `13/16` exact `E1/W1[37:50)` re-syncs, and `max_R` up to `7`, while outer steps at `cnt >= 38` clipped most `R=7` windows and `k=1` anti-double left `lag 2 > lag 3`.

This experiment runs two focused follow-ups:
1. **High-Period Friedman Column-IC Scan (`d = 61..137`) on `data/corpus.json` vs. `N770`'s 32 Euler Controls:**
   - Check `per_panel_full` (`(panel, t mod d)`) and `per_panel_body` (`t >= 1`, `(panel, t mod d)`) for all `d = 61..137` (including `d = 83`), ensuring no periodic spike was missed above `d = 60`.
   - Calibration: verify synthetic `d = 83` periodic cipher still spikes sharply above `d = 82` on `per_panel_full`.
2. **Slow-Outer `k = 2` Cooldown Two-Rotor Fingerprints (`16` seeds `780000..780015` each):**
   - **`TwoRotor_37_k2_slow`**: 37-char `a-z0-9 ` with 2–3 homophones/char, deterministic `k = 2` output cooldown (prefer non-`out[-2:]`), fast inner permutation `g^t`, and slow outer `L_epoch` (`cnt >= 65` or `'5'`).
   - **`TwoRotor_83tok_k2_slow`**: 83-token (`37` singletons + `46` bigrams) with `k = 2` anti-repeat fallback, fast inner `g^t`, and slow outer `L_epoch` (`cnt >= 65` or token `35`).
   - **`AffineInner_37_k2_slow`**: Compact affine inner wheel `g(x) = (a*x + b) mod 83` (`gcd(a,83)=1, a != 1` or `a=1, b != 0`) conjugated by slow outer `L_epoch` (`cnt >= 65` or `'5'`).

## Falsifier / Stop Rules
- All `data/corpus.json` positions are zero-based, header-inclusive, half-open intervals; retrospective descriptive/generative checks only.
- Note that at `d > 68`, within-panel `(panel, t mod d)` has at most 1 pair per residue per panel (`t` and `t + d`), so sample size shrinks rapidly; any excess must still clearly exceed `N770` control maxima and show realistic monoalphabetic/homophonic IC magnitude (`> 0.025`).
- Runtime budget: `< 30` seconds.
