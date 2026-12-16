# OMIT_PREV Multi-Symbol Trigger 2-Class & Adjacent-Punctuation 3-Class XGAK Sweep (14,608 Rules) (N1300)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Closes the `OMIT_PREV` revisit conditions of `N1267` (multi-symbol triggers) and `N1292` (3-Class XGAK `{letters, space, punct}` with adjacent `". "` / `", "` = `U_2 o B` allowed) across all `22` lag-viable strides `s in {9..19, 64..74}` using sound `OMIT_PREV` over-approximation (`T_om = T union (T+1)`, `ORD_om = S union (S+1)`, space `{0, 1}`).
- **Mandatory Planted Calibrations (Arbitrary Unknown `P_0 in S_83`, `s = 14`):**
  - `OMIT_PREV VOWELS_5` (`MONGEAN_0`): recovered **`status = 1`**.
  - `OMIT_PREV 3-CLASS WITH ', '` (`MONGEAN_0 + REV`, real `", "` in `privE`, `H5`, `gapE`): recovered **`status = 1`**.
- **Results (`14,608` rules, `834.5s` on 24 threads; full 4-map `H5+W1S+H1+H6` + strict 1-to-1 distinctness + `W1[63:93)` replay, `300,000` node cap):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `OM_SP_E` (`{0, 5}`, `43 B x 22 s`) | 946 | 946 | 0 | 0 | 27.65s |
| `OM_E_T` (`{5, 20}`, `43 B x 22 s`) | 946 | 946 | 0 | 0 | 52.35s |
| `OM_SP_VOWELS_6` (`43 B x 22 s`) | 946 | 120 | 0 | 826 | 57.91s |
| `OM_VOWELS_5` (`43 B x 22 s`) | 946 | 102 | 0 | 844 | 102.37s |
| `OM_TOP5_ETAOI` (`43 B x 22 s`) | 946 | 100 | 0 | 846 | 78.19s |
| `OM_MOD3_EQ0` (`43 B x 22 s`) | 946 | 77 | 0 | 869 | 87.47s |
| `OM_VOWELS_6Y` (`43 B x 22 s`) | 946 | 71 | 0 | 875 | 83.37s |
| `OM_EVEN_PAR` (`43 B x 22 s`) | 946 | 18 | 0 | 928 | 98.12s |
| `OM_3CLASS_mp1_K28` (`16 B x 22 s x 10 U_2`) | 3,520 | 3,519 | 0 | 1 | 94.12s |
| `OM_3CLASS_mp4_K31` (`16 B x 22 s x 10 U_2`) | 3,520 | 3,147 | 0 | 373 | 152.97s |
| **Total** | **14,608** | **9,046** | **0** | **5,562** | **834.47s** |

- **Exact Exclusion Scope:** Excludes all `9,046` solved (`0 SAT`) `OMIT_PREV` multi-symbol trigger and adjacent-punctuation 3-Class XGAK rules on the `22` lag-viable strides with arbitrary unknown `P_0 in S_83` (`5,562 CAP` remain unresolved, mostly dense 5+ symbol `OMIT_PREV` trigger sets where `|T union (T+1)| >= 10`).
- **Revisit Condition:** Reopen for `5,562 CAP` rules (using exact prev-symbol `OMIT_PREV` tracking instead of `T union (T+1)` over-approximation), non-viable strides, or unknown arbitrary `B in S_83`.
