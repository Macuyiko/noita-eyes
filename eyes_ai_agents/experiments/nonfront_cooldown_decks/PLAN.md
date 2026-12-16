# N774 Plan: Non-Front Equivariant Deck Updates with Bounded Cooldown (G3c)

## Context and Motivation
`N773` showed that `G3b` (an equivariant `emit-before-update` MTF deck with bounded `k`-step output cooldown on a 37-char `a-z0-9 ` alphabet) hits `mean_ic_34 ~ 0.010` and `max_R >= 7` on planted `E4/W4` and `W1/E2` passages, but moving `p0 = slots[0]` to the front (`MTF`) traps high-frequency characters in front 2–4 cycles, causing noisy lag spikes (`lag 2 = 30`, `lag 3 = 34`, or `lag 4 = 48` on individual seeds).

This experiment (`G3c`) tests three non-front equivariant `emit-before-update` deck updates (16 seeds `774000..774015` each, for `k in {1, 2}`) on the exact same frozen 37-char synthetic 9-panel template as `N771`/`N773`:
1. **`MTB` (Move-to-Back):** emit `deck[sl]`, then move `p0 = slots[0]` to index `82` (`deck.append(deck.pop(p0))`).
2. **`SWAP_LAST` (`D3` from `docs/RS02_creator_code_other.md`):** emit `deck[sl]`, then swap `deck[p0]` with `deck[82]`.
3. **`ROT1_SWAP` (Left-rotate-1 + Swap `p0` with `0`):** emit `deck[sl]`, rotate deck left by 1 (`deck = deck[1:] + deck[:1]`), then swap `deck[0]` and `deck[p0]`.

## Measurements and Falsifier
- Measure `(lag 1, lag 2, lag 3, lag 4, mean_ic_34, max_R, resync_cells)` across all `3 x 2 x 16 = 96` synthetic 9-panel runs.
- Success criterion for a generative candidate:
  1. `lag 1 = 0` on all 16 seeds,
  2. Smooth monotone lag recovery `0 < median_lag2 <= median_lag3 < median_lag4` without front-cycle spikes (`max_lag2 <= 12`, `max_lag3 <= 18`),
  3. `mean_ic_34` in `[0.009, 0.015]` (matching actual `0.011658`),
  4. `max_R >= 7` achieved across conjugate `+3`/`+5` passages, and
  5. Non-zero `resync_cells` even with distinct plaintext words at `E1/W1[25:29)`, `[33:37)` and `E4/E5[21:25)`, `[28]`.
- Total runtime budget: `< 60` seconds. No target corpus fitting or parameter retuning after evaluation.
