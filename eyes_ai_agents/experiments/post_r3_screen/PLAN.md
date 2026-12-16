# Post-R3 generative and structural discriminator screen (8 distinct mechanisms)

Written before code execution. All 1,036 Eyes symbols in `data/corpus.json`
were already exposed; this screen evaluates *synthetic planted corpora* (no
actual Eyes key fitting) to identify which genuinely distinct mechanisms
outside `K <= 41` zero-homophony single-trigger R3 (closed for 79,762+ rules
in N1170, N1208, N1209, N1210) actually reproduce the Eyes' joint structural
signature, before investing solver effort in target attacks.

## Target observables (from `data/corpus.json`, zero-based header-inclusive)

1. Distinct symbols = 83; sliding 34-cell `mean_IC34` ≈ `0.01165`.
2. `body_lag1 == 0` (exact); short-lag ordering **`lag 2 < lag 3`**
   (actual body lags 1..4 = `[0, 5, 9, 26]`).
3. Post-divergence literal re-syncs: exact `E1/W1[29:33)` (4 cells) +
   `[37:50)` (13 cells) and `E4/E5[25:28)` + `[29:32)` + `[38:41)` (9 cells),
   total 26 cells across 5 runs.
4. Full-valid deranged non-commuting shifted isomorphs on planted `H5`
   (`W1[29:57)~E2[34:62)`), `W1S` (`W1[34:60)~W1[64:90)`), `H1`
   (`E2[39:63)~E2[74:98)`), and `H3` (`E4[68:101)~W4[71:104)`).
5. Cluster-2 `N1132` junction: dense partner turnover across a 3-vs-4-vs-3
   variable slot (`E4[65:68)` / `E5[66:69)` / `W4[67:71)`), including
   `E4/E5` breaking its bijection *without* an offset shift (actual: 1 of 5
   shared labels keeps partner; `W4/E5` 0 of 9).
6. 100% unique inverse decryption verified on every single planted run.

## Eight candidate mechanisms (16 fresh prose seeds each = 128 runs)

1. **`M1_R1_HOMO83_PARITY`**: Homophonic `K=83` (pools 2..4, word-position
   indexed, skip previous symbol), `A = id` inside words, `P <- P o G_{wlen%2}`
   at space (`G_0, G_1` non-commuting).
2. **`M2_R1_HOMO83_ROT`**: Homophonic `K=83` + `P <- P o R_37` every step +
   `P <- P o G` at space (no `K <= 37` read window).
3. **`M3_OMIT_PREV_S1_K37`**: Omit-previous-output (`slot = p if p < q else p+1`)
   + `R_1` on non-space + `G` on space, `K=37` (100% reversible, left-equivariant,
   allows small strides `s=1` with zero doubles).
4. **`M4_OMIT_PREV_K63`**: Same omit-previous-output + `R_37` / `G` on space,
   wide mixed-case + digits + punctuation alphabet (`K=63`, `s=37`, impossible
   under fixed-window `K <= 41` no-double).
5. **`M5_OMIT_PREV_S1_K63`**: Same omit-previous-output + `R_1` / `G` on space,
   wide alphabet (`K=63`, `s=1`).
6. **`M6_TWO_TRIG_R3`**: Two distinct trigger characters in `K=37`: space -> `G_1`,
   one rare letter (`'e'` or `'t'` or `'.'` — specifically `'r'` / ~5% freq, plus
   separate variant with rare `'p'`/`'w'` ~2%) -> `G_2`, normal -> `R_37`.
   (Tested as `M6a_TWO_TRIG_RARE` ~2% second trigger and `M6b_TWO_TRIG_MED` ~6%.)
7. **`M7_ROT_SWAP_LAST`**: Global rotation `R_37` + Petri's `DrawACard`
   per-letter `swap(p, 82)` (`P <- P o swap(p, 82) o R_37`, `K=37`).
8. **`M8_ROT1_SWAP_LAST`**: Slow rotation `R_1` + per-letter `swap(p, 82)`
   (`P <- P o swap(p, 82) o R_1`, `K=37`, structural no-double via slot 82).

## Predeclared decision gate

No Eyes key fitting in this screen. Advance to an exact target attack ONLY
mechanisms that simultaneously achieve:
- 16/16 exact unique decryption and `body_lag1 == 0`,
- `mean_IC34` in `[0.0095, 0.0145]`,
- `>= 10/16` seeds with `E1/W1[37:50)` exact 13/13 re-sync (or >= 20 total re-sync cells),
- `>= 8/16` full-valid planted `H5` and `H3` bijections,
- Non-trivial `N1132` `E4/E5` partner breakage (median kept fraction `<= 0.50` when
  E4/E5 differ by a 3-char variable slot with different word-boundary structure).
Record `lag 2 < lag 3` match rate explicitly as a primary tie-breaker.
