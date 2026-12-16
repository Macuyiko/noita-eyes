# N1324 — All 240 Ordered Flagship `(U_space, U_punct)` Pairs 3-Class XGAK Sweep

## Motivation
Under `N1313` (dominant-class lower bound $w_0 \ge 87.7\text{--}92.1\%$), **3-Class `{letters, space, punct}`** with adjacent punctuation+space (`". "` / `", "` -> `U_2 o B`) is the #1 surviving non-commuting `n`-Class XGAK model. `N1292` only tested `16` paired `(U_1, U_2)` combinations; here we test **all `16 x 15 = 240` ordered distinct flagship `(U_space, U_punct)` shuffle pairs** across all `82` strides `s in 1..82` under arbitrary unknown `P_0 in S_83`.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 3-Class solver (`H5 + W1S + H1 + H6`, strict 1-to-1 slot distinctness, adjacent `punct+space` allowed, `mp in {1, 4}` punctuation tokens with `K = 27 + mp`, `500k` node cap).
- **Planted Calibration:** `(U_space = FARO_OUT, U_punct = PILES_4_FWD, mp = 4, s = 35)` -> **`status=1`** (`100%` recovery).

## Real-Corpus Results (`39,360` arbitrary-deck rules, `582.52s`)
| Batch | Rules (`240 pairs x 82 s`) | `NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|
| `3CLASS_240P_mp1_K28` (`1` punct token, `K=28`) | `19,680` | **`19,653` (`99.86%`)** | **`0`** | `27` | `186.70s` |
| `3CLASS_240P_mp4_K31` (`4` punct tokens, `K=31`) | `19,680` | **`19,528` (`99.23%`)** | **`0`** | `152` | `395.82s` |
| **Total** | **`39,360`** | **`39,181` (`99.55%`)** | **`0`** | **`179`** | **`582.52s`** |

## Scope & Revisit Condition
- Excludes arbitrary-deck Plain 3-Class `{letters, space, punct}` (with adjacent `punct+space`, `mp in {1, 4}`, `K in {28, 31}`) across all `240` ordered distinct flagship `(U_space, U_punct)` pairs and all `82` strides (`179` capped rules remain unresolved, not excluded).
- Reopen for `OMIT_PREV` 3-Class across all `240` pairs (`22` viable strides), or non-flagship/arbitrary `U_space, U_punct in S_83`.
