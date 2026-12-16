# Sequential PRNG (P0, B) Screen With pos 0 Stepping by B (P_1 = P_0 o B; 2.24B Pairs) (N1291)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Closes Blind Spot #2 surfaced by `n`-Class XGAK analysis: if `pos 0` holds digits `'1'..'9'` belonging to the non-alpha trigger class (`B`), then all 9 panels execute `B` at `pos 0` (`P_1 = P_0 o B`, 100% synced at `pos 1`), whereas all prior PRNG screens (`N1240`, `N1246`, `N1251`, `N1256`, `N1268`–`N1287`) tested `P_1 = P_0` or `P_1 = P_0 o R^s`.
- **Scope:** `160M` seeds (`0..10M` + Unix `2017-01-01..2021-10-01`) x `7` Petri/C++ PRNGs (`PM_FLR BWD/FWD`, `PM_MOD BWD`, `MSVC BWD/FWD`, `MSVC^12 BWD`, `GLIBC BWD`) x both sequential orders `(P_0, B)` and `(B, P_0)` = `2,240,000,000` (`2.24B`) sequential `(P_0, B)` pairs. Evaluates `P_1 = P_0 o B` under Plain `R^s` & exact `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), `shift_t0 in {0, 1}`, and **both** standard (`F2`, `F4`) **and** symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings, with full `pos 0` header-span (`P_0^{-1}`) and `E1[1:16)` replay verification on every strong hit.
- **Mandatory Planted Calibration:**
  - `PM_FLR_BWD` seed `1600000123` (`P_1 = P_0 o B`, `E1="the "`, `W2="this "`): recovered `found = True` (`code=12`).
- **Results (`617.6s` total on 24 threads):**

| PRNG (`160M` seeds each) | `(P_0, B)` Strong | `(B, P_0)` Strong | Time |
|---|---:|---:|---:|
| `PM_FLR_BWD` | 1 | 3 | 80.97s |
| `PM_FLR_FWD` | 1 | 1 | 84.93s |
| `PM_MOD_BWD` | 0 | 4 | 81.25s |
| `MSVC_BWD` | 0 | 1 | 79.30s |
| `MSVC_FWD` | 0 | 2 | 104.65s |
| `MSVC12_BWD` | 0 | 1 | 94.56s |
| `GLIBC_BWD` | 1 | 2 | 102.55s |
| **Total (`2.24B` pairs)** | **3** | **14** | **628.2s** |

- **Full Verification:** Across all `17` strong raw hits (`F4=0`, `F2+p6=0`, `E1_SP5=0`), every candidate failed both `pos 0` header compactness (`h_span >= 47`) and `E1[1:16)` replay (best `ok = 10/15`: `hold_i[24][15]...`, `saa_l[69]u[27]...`, random headers) -> **`0` coherent openings**.
- **Exact Exclusion Scope:** Excludes all `2.24B` listed sequential PRNG `(P_0, B)` / `(B, P_0)` pairs (`0..10M` and Unix `2017-01-01..2021-10-01`) under `pos 0` stepping by `B` (`P_1 = P_0 o B`), Plain & `OMIT_PREV` `R^s`, `3` layouts, `shift_t0 in {0, 1}`, and standard/symmetric English/Finnish openings.
- **Revisit Condition:** Reopen only for independent `(P_0, B)` seeds, `P_1 = P_0 o U_digit` with `U_digit != B`, MT19937/Python PRNGs, or arbitrary non-PRNG `(P_0, B)`.
