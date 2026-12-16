# isalpha(p) 2-Class XGAK With Adjacent Non-Alpha Triggers Allowed (", " / ". " = B o B) (N1290)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Closes Blind Spot #1 surfaced by `n`-Class XGAK analysis: if spaces and punctuation share the non-alpha trigger class (`if isalpha(p): R^s else: B`), then `", "` and `". "` emit **adjacent triggers** (`z_t = z_{t+1} = 1`, `B o B`). Almost all prior arbitrary-deck sweeps enforced `no_adj = True` (`prose = True`), which directly rejected a planted witness containing `", "`.
- **Mandatory Planted Calibrations (WITH real `", "` inside `privE`, `H5`, and `gapE`):**
  - `ADJ_TRIG m=1` (`", "` as `0, 0`): `prose = True` -> `status = 0` (rejected!), `prose = False` -> **`status = 1`** (`41,788` nodes).
  - `ISALPHA m=4` (`TRIG = {0..3}`, `ORD = {4..29}` with `", "`): **`status = 1`**.
- **Results (`22,102` arbitrary-deck rules across all `43` catalog `B`, `632.0s` on 24 threads):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `NOADJ_PLAIN_K27_ALL82` (`prose=False`, unpinned, all `82 s`) | 3,526 | 3,526 | 0 | 0 | 23.53s |
| `NOADJ_PLAIN_K37_ALL82` (`prose=False`, unpinned, all `82 s`) | 3,526 | 3,524 | 0 | 2 | 42.32s |
| `NOADJ_OMIT_K27_V22` (`prose=False`, unpinned, `22` viable `s`) | 946 | 945 | 0 | 1 | 30.50s |
| `ISALPHA_m2_K28_ADJ2` (`TRIG={0..1}`, `ORD={2..27}`, `max_r1=2`) | 3,526 | 3,526 | 0 | 0 | 23.22s |
| `ISALPHA_m4_K30_ADJ2` (`TRIG={0..3}`, `ORD={4..29}`, `max_r1=2`) | 3,526 | 3,526 | 0 | 0 | 69.63s |
| `ISALPHA_m8_K34_ADJ2` (`TRIG={0..7}`, `ORD={8..33}`, `max_r1=2`) | 3,526 | 3,400 | 0 | 126 | 194.41s |
| `ISALPHA_m12_K38_ADJ2` (`TRIG={0..11}`, `ORD={12..37}`, `max_r1=2`) | 3,526 | 808 | 0 | 2,718 | 248.35s |
| **Total** | **22,102** | **19,255** | **0** | **2,847** | **632.0s** |

- **Exact Exclusion Scope:** Excludes all `19,255` solved (`0 SAT`) adjacent-trigger (`no_adj = False`) and multi-slot `isalpha(p)` (`m in {2, 4, 8, 12}` non-alpha trigger slots, `max_r1 = 2`) right-action R3 rules over the `43`-shuffle catalog with arbitrary unknown `P_0 in S_83` (`2,847 CAP` remain unresolved, mostly `m = 12`).
- **Revisit Condition:** Reopen for `2,847 CAP` rules, `OMIT_PREV` multi-slot `isalpha(p)`, 3-Class XGAK (`U_2 != B` on punct), or unknown arbitrary `B in S_83`.
