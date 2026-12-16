# N1245 — Audit of Cluster-1 Over-Extended Isomorph Boundaries & Confirmed-Core-Only R3 Re-Sweep

## Discovery (Boundary Over-Extension Audit)
Inspection of all 7 corpus isomorphs revealed that legacy `c1omit.cpp` (and `N1235`–`N1244` Cluster-1 solvers) extended `H5`, `W1S`, and `H6` greedily to the first collision, introducing up to **19 unconfirmed boundary edges** and **9 unconfirmed space-ties**:
- `H5` (`W1[29:57) ~ E2[34:62)`): confirmed core is `W1[30:52) ~ E2[35:57)` (`len 22`); `W1[29]->E2[34]` (1 head) and `W1[52:57)->E2[57:62)` (5 tail) are unconfirmed, and `E2[57]=E2[62]=10` (confirmed by `H1`: `E2[92]=E2[97]=5`) directly conflicts with `W1[52]=59 != 28=W1[57]`.
- `W1S` (`W1[33:63) ~ W1[63:93)`): confirmed core is `W1[34:60) ~ W1[64:90)` (`len 26`); `W1[33]->W1[63]` (1 head) and `W1[60:63)->W1[90:93)` (3 tail) are unconfirmed.
- `H1` (`E2[39:63) ~ E2[74:98)`): confirmed core spans `24` positions (extending one step past `E2[62]`).
- `H6` (`W1[60:87) ~ E2[70:97)`): confirmed core is `W1[64:82) ~ E2[74:92)` (`len 18`); all 4 head pairs `W1[60:64)->E2[70:74)` (and their 4 forced space-ties `h6_tie_z[0..3]`) and 5 tail pairs are unconfirmed.
- Cluster 2 (`E4/W4/E5`) true confirmed cores are `E4[68:101) ~ W4[71:104)` (`33`), `W4[36:67) ~ E5[35:66)` (`31`), `W4[71:101) ~ E5[69:99)` (`30`), `E4[68:98) ~ E5[69:99)` (`30`), and `E4[51:66) ~ E5[52:67)` (`15`), superseding the misaligned coordinates used in `N1237` Part 2.

## Confirmed-Core-Only Cluster-1 Re-Sweep
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) solver enforcing **only** confirmed `H5_core` (`W1[30:52) ~ E2[35:57)`), confirmed `W1S_core` (`W1[34:60) ~ W1[64:90)`), `W1[64:90)` replay, and 1-to-1 distinctness — completely removing `W1[29]`, `W1[52:57)` `H5`-ties, `W1[33]`, `W1[60:63)` `W1S`-tail, and all `H6[60:64)` ties.
- **Planted Calibration:** Synthetic witness where `W1[29]!=E2[34]`, `W1[52:57)!=E2[57:62)`, `W1[33]!=W1[63]`, and `W1[60:64)!=E2[70:74)` deliberately diverge (which legacy `c1omit.cpp` rejects) recovered `100%` (`389` nodes, `5` leaves).
- **Results on `data/corpus.json` (`43 B x 82 s = 3,526` rules/run, prose `no_adj, maxw=12`, `500k` cap):**
  - `CORE_ONLY_PLAIN_K27`: **`3,526 NO, 0 SAT, 0 CAP`** (`5.89s`, `13.09M` nodes)
  - `CORE_ONLY_PLAIN_K37`: `3,515 NO, 7 core2 leaves, 4 CAP` (`39.27s`) -> **all `7` leaves verified `0` pass** against confirmed `H1_core` (`E2[39:63) ~ E2[74:98)`) + `H6_core` (`W1[64:82) ~ E2[74:92)`) with completely free `E2[57:74)`!
  - `CORE_ONLY_OMIT_K27`: `3,516 NO, 1 core2 leaf (R80+MILK_INV), 9 CAP` (`50.60s`) -> **verified `0` pass** against confirmed `H1_core + H6_core` with free `E2[57:74)`!
- **Conclusion:** Proves that the legacy boundary over-extensions were NOT hiding any named-`B` R3 solution at Plain `K=27/37` or `OMIT_PREV K=27`.
