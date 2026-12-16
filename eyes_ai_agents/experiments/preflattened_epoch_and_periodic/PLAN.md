# N777 Plan: Pre-Flattened Rare-Epoch (F1), Bounded-Cooldown Periodic d>=22 (F2), and Anti-Double Rare-Epoch (F3) Fingerprints

## Context and Motivation
`N770–N776` established:
1. `N776` showed static class-equivariance (`C1`) across `H5, H5_E1, H1, H3` collapses `62/83` labels via the single `z=26` bridge (`(16, 19)`), pushing toward either distinct-word bursts (`E1[33:37) != W1[33:37)`) or slot-moving decks (`G3c`).
2. `N771` ruled out 37-char static/rare-epoch LRU homophony (`G1`, `G2`) because `IC_34` rose to `0.022–0.030` (~2x actual `0.0117`) and infinite-LRU drifted out of `max_R >= 7`.
3. `N772`/`N773` ruled out single-generator clocks `c_t = g^t(S_0(p_t))` (`H3+H5` 4-edge commutation conflict) and showed surviving injective periodic models require `d >= 22` to stay within `<= 36` symbols per phase.

This experiment tests three concrete generative models (`16` synthetic seeds `777000..777015` each, using `N771`'s 9-panel template with distinct-word bursts at `E1/W1[25:29)`, `[33:37)` and `E4/E5[21:25)`, `[28]`, `[32:38)` and planted `E4/W4` 34-cell + `W1/E2` 28-cell repeated passages):
- **`F1` (83-Token Pre-Flattened Rare-Epoch Cipher):** 37 singletons + 46 common English-like bigrams (`83` tokens, greedy longest match, `k=1` anti-double split/fallback) passed through rare-trigger epoch permutations `S_k` (changing only at rare counter/marker triggers).
- **`F2` (`d = 22` and `d = 29` Independent-Phase Periodic + `k=1` Anti-Double Homophony):** 37-char alphabet with 2–3 homophones per character at each independent phase `S_{t mod d}` (`d in {22, 29}`), avoiding `c_t == c_{t-1}`.
- **`F3` (37-Char Rare-Epoch + `k=1` Bounded Anti-Double Homophony):** Same `S_k` rare-epoch mechanism as `G2`, replacing infinite-history LRU with deterministic `k=1` anti-double fallback (`slots[0]` unless `S_k[slots[0]] == c_{t-1}`, else `slots[1]`) to isolate whether bounded `k=1` recovers `max_R >= 7` and whether `IC_34` stays too high.

## Falsifier / Stop Rules
- All measurements are synthetic generative diagnostics (`lag 1..4`, `mean_ic_34`, `max_R`, `E1/W1[37:50)` exact re-sync count, total `resync_cells`); no target key fitting or plaintext claim.
- A model class is falsified as a complete generative match if it fails any of: `lag 1 = 0`, `mean_ic_34 in [0.009, 0.015]`, `max_R >= 7`, or exact `E1/W1[37:50)` (`13/13`) re-sync.
- Runtime budget: `< 60` seconds.
