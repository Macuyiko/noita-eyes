# 100% Exhaustive Park-Miller 16807 Symmetric-Opening & Mod-Draw Screen (8.59B States) (N1294)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Closes the final remaining gaps on **100.0000%** of Park-Miller `16807` (Noita & Petri `poro` #1 PRNG, `2^31 - 2 = 2,147,483,646` states) left open by `N1283`:
  1. `PM16807` float-floor (`BWD` & `FWD`) under **symmetric openings** (`W2[3]=SP`, `W2[4]=SP`, `E1[5]=SP`, e.g., `"the "`/`"this "`, `"in "`/`"into "`, `"this "`/`"there "`).
  2. `PM16807` **mod-draw (`st % (i+1)`)** (`BWD` & `FWD`) under **both** standard (`F2`, `F4`) **and** symmetric (`W2[3]=SP`, `W2[4]=SP`, `E1[5]=SP`) openings.
  Completely independent of `B` (valid for **any** arbitrary unknown secret `B in S_83`), covering both Plain `R^s` & exact `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`.
- **Mandatory Planted Calibration:**
  - High 31-bit state `st = 1,928,374,655` (`PM16807_MOD_FWD`, `W2_SP4`: `E1="this "`, `W2="the "`): recovered **`found = True`** (`code=31`).
- **Results (`826.44s` total on 24 threads; `8,589,934,584` exhaustive states):**

| Exhaustive Sweep (`100%` of `2^31 - 2` States) | States | Strong Hits | Breakdown | Time |
|---|---:|---:|---|---:|
| `EXH_PM16807_FLR_SYM_BWD` (float-floor sym) | 2,147,483,646 | 22 | `31: 10, 131: 12`, `E1_SP5=0` | 213.99s |
| `EXH_PM16807_FLR_SYM_FWD` (float-floor sym) | 2,147,483,646 | 15 | `31: 5, 131: 7, 32: 1, 132: 2`, `E1_SP5=0` | 165.28s |
| `EXH_PM16807_MOD_ALL_BWD` (mod-draw all) | 2,147,483,646 | 29 | `F4=0, F2+p6=0, E1_SP5=0` | 239.38s |
| `EXH_PM16807_MOD_ALL_FWD` (mod-draw all) | 2,147,483,646 | 36 | `F4=2` (`stuff[42]/stript`, `sheet[32]/sharky`), `E1_SP5=2` (`fire_/findsn`) | 207.79s |
| **Total** | **8,589,934,584** | **102** | **0 coherent openings** | **826.44s** |

- **Direct Inspection of Highlights:** `EXH_PM16807_MOD_ALL_FWD st=992603925` (`thus_/the_`, `sh=1`) decodes `pos 0` headers to random garbage (`a, [76], [38], [59], _, [30], c, [58], x`); both `F4` hits (`stuff[42]/stript`, `sheet[32]/sharky`) and `E1_SP5` (`fire_/findsn`) fail immediately at `pos 6`.
- **Exact Exclusion Scope:** Combined with `N1283`, excludes **100.0000%** of Park-Miller `16807` (both float-floor and `mod`-draw, both `BWD` and `FWD`) initial decks `P_0` under Plain & `OMIT_PREV` `R^s` across both standard and symmetric opening lengths (`3` layouts, `shift_t0 in {0, 1}`) for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only if `pos 0` steps by non-`R^s` `U_digit`/`B`, opening uses non-`R^s` steps, trigger fires before space (e.g., interior letter `'e'`), or non-standard alphabets.
