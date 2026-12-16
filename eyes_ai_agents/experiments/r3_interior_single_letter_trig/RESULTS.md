# Interior Single-Letter Trigger 2-Class XGAK (TRIG = {k} for k = 1..25, Allowing Double Letters & 28-Char Gaps) (N1295)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Tests a previously uncovered 2-Class XGAK family where a **single interior letter** (e.g., `'e'`, `'t'`, `'a'`, `'o'`, `'i'`, `'n'`, `'s'`) triggers `B` while all other 26 symbols (including space) step by `R^s`. This family escaped both prior arbitrary-`P_0` sweeps (which placed `TRIG` at the edge `0`/`26`, forbade adjacent double-letter triggers `'ee'`/`'tt'`/`'oo'`, capped trigger-free gaps at `max_wlen = 12`, and hardcoded `privW` to `z = 0`) and prior `B`-independent `P_0` screens (where `'e'` fires inside `pos 1..5` before the first space).
- **Solver:** Exact 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`solve_interior_hole`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, allowing double-triggers `max_r1 = 2`, unlimited trigger-free gaps up to 28+ chars, and `z = 1` inside `privW`, `300,000` node cap).
- **Mandatory Planted Calibration:**
  - Planted arbitrary `P_0 in S_83` with `TRIG = {5}` (`'e'`), `MONGEAN_0`, `s = 35`, containing **real `'ee'` double-triggers inside `privE` and `H5` plus a 20-char `'e'`-free span**: recovered **`status = 1`** in `21,123` nodes.
- **Results (`36,320` rules across `16` flagship `B`, `474.55s` on 24 threads):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `INTERIOR_PLAIN_K27` (all `25` slots `k = 1..25` x `16 B` x `82 s`) | 32,800 | 32,701 | 0 | 99 | 212.83s |
| `INTERIOR_OMIT_K27_TOP10_V22` (top `10` letters `e,t,a,o,i,n,s,h,r,d` x `16 B` x `22` viable `s`) | 3,520 | 3,192 | 0 | 328 | 261.72s |
| **Total** | **36,320** | **35,893** | **0** | **427** | **474.55s** |

- **Exact Exclusion Scope:** Excludes all `35,893` solved (`0 SAT`) interior single-letter trigger (`TRIG = {k}`, `ORD = {0..26} \ {k}`) 2-Class XGAK rules over the `16` flagship shuffles with arbitrary unknown `P_0 in S_83`, double-triggers allowed, and no 12-char gap limit (`427 CAP` remain unresolved).
- **Revisit Condition:** Reopen for `427 CAP` rules, remaining `27` catalog `B`, `2`-letter sparse interior triggers (`{'e', 't'}`, `{' ', 'e'}`), or unknown arbitrary `B in S_83`.
