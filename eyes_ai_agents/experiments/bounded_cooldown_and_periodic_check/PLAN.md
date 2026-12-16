# N773 Plan: Bounded-Cooldown Equivariant Deck Fingerprint and Periodic Component-Count Check

## Context and Motivation
`N770`, `N771`, and `N772` narrowed the cipher space as follows:
1. `N770`: `lag 3 = 9` (`1/32` controls) and `26` post-divergence literal re-sync cells (`0/32` controls); `Z/83Z` cyclic shifts fail every pair among `{H1, H3, H5}`.
2. `N771`: Static/rare-epoch 37-char LRU homophony (`G1`, `G2`) is falsified by `IC_34 ~ 0.022–0.030` vs actual `0.011658`. `G3` (equivariant `emit-before-update` MTF deck) matched flat `IC_34 = 0.0141`, but infinite-history `last_used_slot` broke `E4/W4` phase alignment (`max_R <= 5`) and gave `lag 2 > lag 3` (`10 > 7`).
3. `N772`: Arbitrary-set single-generator clocks `c_t = g^t(S_0(p_t))` fail `{H3, H5}` by a 4-edge commutation conflict; general periodic substitution `c_t = S_{t mod d}(p_t)` eliminates periods `1..10, 13, 15, 16, 19, 20, 30, 35, 38, 40, 43, 45` under `H1+H3+H5`, leaving `11, 12, 14, 17, 18, 21..`.

This experiment tests two concrete questions:
1. **Short-window cooldown (`k = 1, 2, 3`) in an equivariant `emit-before-update` MTF deck (`G3b`):**
   Replace infinite-history `last_used_slot` in `N771`'s `G3` with a **bounded `k`-step output cooldown** (`k in {1, 2, 3}`): pick `slots[0]` unless `deck[slots[0]]` appeared in the last `k` ciphertext outputs, otherwise `slots[1]` (or `slots[2]`). Measure `(lag 1..4, mean_ic_34, max_R, resync_cells)` across `16` synthetic 37-char corpora (`seeds 773000..773015`) under both:
   - *Distinct-word bursts* (where `E1/W1[25:29)`, `[33:37)` and `E4/E5[21:25)`, `[28]` are distinct plaintext), and
   - *Homophone-only bursts* (same plaintext at those bursts, distinct initial slot perturbation) to quantify whether bounded cooldown recovers `max_R >= 7` and `lag 2 < lag 3`.
2. **Component / Alphabet-Size Lower Bounds on `N772` Surviving Periods (`d in {11, 12, 14, 17, 18, 21..40}`):**
   For each period `d` surviving `H1+H3+H5` up to `d = 40`, compute the exact number of distinct observed `(phase, symbol)` pairs across `data/corpus.json`, the number merged by `H1+H3+H5`, and the minimum distinct plaintext symbols implied across all `d` phases (plus per-phase symbol coverage) to test whether small periods (`11..18`) leave `S_r` nearly unconstrained or force structural degeneracy.

## Falsifier / Stop Rules
- All corpus positions are zero-based, header-inclusive, half-open intervals; no target fitting or language decoding is performed.
- If `G3b` (`k = 1, 2, 3`) still fails to achieve `max_R >= 7` or `lag 2 < lag 3 < lag 4` across all `3 x 16 = 48` synthetic corpora, simple MTF-by-char with bounded cooldown is falsified as a generative match for `data/corpus.json`'s joint fingerprint.
- Runtime budget: `< 60` seconds. No parameter retuning after evaluation.
