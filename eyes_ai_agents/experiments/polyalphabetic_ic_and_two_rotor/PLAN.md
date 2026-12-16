# N779 Plan: Periodic Column-IC Scan (d=1..60) and Two-Rotor Polyalphabetic Fingerprint

## Context and Motivation
`N770–N778` closed the local binary world-seed trail and showed that static/rare-epoch `<=37`-char or 83-token bigram tables fail flat `IC_34` (`0.021–0.062` vs `0.0117`), independent-phase periodic `d=22, 29` destroys `max_R >= 7` (`[2, 2]`), and single-generator `c_t = g^t(S_0(p_t))` fails `{H3, H5}` by 4-edge commutation (`60 = 49`).

This experiment runs two decisive polyalphabetic checks:
1. **Friedman Periodic Column-IC Scan (`d = 1..60`) on `data/corpus.json` vs. `N770`'s 32 Matched Euler Controls:**
   - Compute exact column Index of Coincidence for every `d in 1..60` under both:
     - *Shared-phase across all 9 panels* (`t mod d` on full `[0:]` and body `[1:]`), testing a common periodic polyalphabetic key `S_{t mod d}` across panels.
     - *Independent per-panel phase* (within each panel `(panel, t mod d)` pooled across panels), testing per-panel periodic keys even with arbitrary panel offsets.
   - Calibration first: confirm strong IC spikes on synthetic `d=17` non-homophonic (`37`-char) and `d=22` homophonic (`2–3` homophones/char) periodic corpora.
2. **Two-Rotor / Slow-Fast Polyalphabetic Generative Fingerprint (`c_t = L_epoch(g^t(S_0(p_t)))`, 16 seeds `779000..779015`):**
   - Fast inner permutation `g` steps every symbol `t` (preventing high `IC_34`), while slow outer permutation `L_epoch` steps only at rare triggers (`ch == '5'` or counter `>= 38`, preserving `[1:50)` re-syncs and breaking `N772` commutation across `H3` vs `H5`).
   - Test both (a) `37`-char `k=1` anti-double homophony (`TwoRotor_37_k1`), and (b) `83`-token (`37` + `46` bigrams) `k=1` anti-double (`TwoRotor_83tok_k1`).

## Falsifier / Stop Rules
- All `data/corpus.json` positions are zero-based, header-inclusive, half-open intervals; retrospective descriptive/generative checks only.
- If `data/corpus.json` shows no `IC(d)` peak above the 32 `N770` matched Euler controls across `d = 2..60`, any low-period (`<=60`) fixed-alphabet polyalphabetic cipher with monoalphabetic or 2–3 homophone columns is ruled out as a column-IC anomaly.
- Runtime budget: `< 30` seconds.
