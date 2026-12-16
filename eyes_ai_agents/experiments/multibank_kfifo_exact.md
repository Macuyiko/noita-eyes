# N2280 — Exact Deductive Weak-Policy & Reset-Free Exclusions for Outer $k$-FIFO Buffers and `82+1` Multi-Bank / Stationary-Bank Deck Architectures

## Scope & Method
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive raw body `raw[1, end)` (`1,027` cells).
- **Alignment policy:** Theorem 1 requires **ZERO weak ties and ZERO common reset**; Theorems 2–3 require only the **60 repeat-supported weak ties** (`hold2_offset.ties`) and hidden-card token peeling (`hold2_sched.trace`, reset-free); Theorem 4 uses common `raw 1` reset and the 60 weak ties only. **No alphabet-size cap** (holds for every $K \le 82/83$), no language/class/layout assumptions.
- **Script:** `experiments/multibank_kfifo_exact.py` (`SHA-256: 0c30dab05bdea732c427ae0cb783ab11a321424059998536fa79fa9f24e301a4`), total runtime `320.46s`.

## Planted Compatibility Controls (`4 / 4 PASS`)
All four planted controls across `mode = 0` (self-bank rotation) and `mode = 1` (other-bank rotation) at `B0 in {50, 62}`, `K in {41, 58}` passed exact CP-SAT cleanly:
- `CTRL_M0_B50_K41`: `OPTIMAL` (`0.03s`, `104` branches)
- `CTRL_M0_B62_K58`: `OPTIMAL` (`0.47s`, `9,746` branches)
- `CTRL_M1_B50_K41`: `OPTIMAL` (`0.64s`, `19,584` branches)
- `CTRL_M1_B62_K58`: `OPTIMAL` (`0.49s`, `24,245` branches)

## Main Exact Deductive Theorems

### Theorem 1 — Universal Pure $k$-FIFO Hidden Buffer Exclusion ($k \ge 2$, ZERO Weak Ties, ZERO Reset)
- **Model:** Any cipher whose outer layer is a pure $k$-slot FIFO hidden buffer ($k \ge 2$: emitted card enters slot $83 - k$, shifts 1 slot per step, re-enters the active deck after $k$ steps) layered over **any** inner cipher on $83 - k$ symbols (deck, rotor, non-deck, arbitrary $K$).
- **Proof:** Every pure $k$-FIFO ($k \ge 2$) structurally forces `lag-1 == lag-2 == ... == lag-k == 0`. However, `data/corpus.json` contains **5 exact raw body lag-2 repeats**:
  `('E3', 27, 29, 13)`, `('W2', 21, 23, 12)`, `('W3', 26, 28, 19)`, `('W3', 76, 78, 37)`, and `('W3', 94, 96, 11)`.
- **Result:** **100% EXCLUDED** for all $k \ge 2$ without any alignment, reset, or alphabet assumption.

### Theorem 2 — Reset-Free Multi-Bank Block-Size Lower Bound on `82+1` (ANY Within-Bank Permutations, ANY $K \le 82$)
- **Model:** Any partition of `deck[:82]` into disjoint banks $B_1, \dots, B_m$ behind a hidden card where each step applies **arbitrary input-dependent within-bank permutations** $\pi_{b, p} \in S_{|B_b|}$ (no cross-bank moves in the peeled inner deck).
- **Proof:** In the peeled 82-token stream `T`, every token stays in its own bank forever, so every weak-tie connected component must lie inside a single bank. The exact 82-token weak-tie connected component sizes are:
  `[20, 9, 6, 2, 2, 2, 2, 2]` (`8` non-singletons summing to `45`) + `37` singletons.
- **Result:** Proves **`max_b |B_b| >= 20`** — excluding every disjoint multi-bank partition with max bank size $\le 19$ (e.g., `41x2`, `16x5+2`, `10x8+2`, `8x10+2`, `5x16+2`), reset-free, at any $K \le 82$.

### Theorem 3 — Universal Stationary-Bank Capacity Bound on `82+1` (ANY Active-Bank Update, ANY $K \le 82$)
- **Proof:** Every single one of the `8 / 8` non-singleton weak-tie components (`20 + 9 + 6 + 5*2 = 45` tokens) contains distinct-token ties and therefore cannot reside in a stationary (identity-update) bank.
- **Result:** Proves **`|B_active| >= 45` (`|B_stat| <= 37`)** for **any** arbitrary active-bank update rule in $S_{|B_{\text{active}}|}$. Immediately excludes **all `41 + 41` one-stationary-bank architectures** (including all `160` `41 + 41` one-stationary-bank rotation pairs) with `0` solver branches.

### Theorem 4 — Sharp Exact CP-SAT Classification of ALL 2-Bank One-Rotating + One-Stationary Splits `B0 + B1 = 82` (`B0 in 1..81`, $\gcd(S_0, B_0) = 1$, $S_1 = 0$, ANY $K \le 82$)
By $\mathbb{Z}_{B_0}^*$ unit scaling, $S_0 = 1$ covers every stride coprime to $B_0$. Every feasible $B_0$ was independently forward-replayed across all `1,027` raw body cells `raw[1, end)` and verified against all `60` weak ties:
- **`mode = 0` (Self-bank rotation: reading bank 0 rotates bank 0 by $S_0$; reading bank 1 leaves both banks unchanged):**
  - **100% SHARP (`0 / 81` unknowns):**
  - **`58 / 81` PROVED `INFEASIBLE`:** `B0 in 1..56` and `B0 in {80, 81}` (at any $K \le 82$).
  - **`23 / 81` COMPATIBLE:** `B0 in 57..79` (`23 / 23` verified 1,027-cell raw forward-replay witnesses at `K = 82`).
- **`mode = 1` (Other-bank rotation: reading bank 1 rotates bank 0 by $S_0$; reading bank 0 leaves both banks unchanged):**
  - **`66 / 81` PROVED `INFEASIBLE`:** `B0 in 1..59` and `B0 in 75..81` (at any $K \le 82$).
  - **`7 / 81` COMPATIBLE:** `B0 in 65..71` (`7 / 7` verified 1,027-cell raw forward-replay witnesses at `K = 82`, `sq = 14,309..14,929`).
  - **`8 / 81` `UNKNOWN` (25s cap, NOT excluded):** `B0 in {60, 61, 62, 63, 64, 72, 73, 74}`.

## Limits & Open Scope
- All `30` verified compatible witnesses (`23` for `mode = 0`, `7` for `mode = 1`) are exposed numerical witnesses at `K = 82`, not plaintext claims.
- The `8` `UNKNOWN` `mode = 1` boundary sizes (`60..64, 72..74`), non-coprime strides $\gcd(S_0, B_0) > 1$ for composite $B_0 \ge 45$, and both-banks-rotating (`S0 != 0, S1 != 0`) bank-selected rotations at low $K$ remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with ortools python -B experiments/multibank_kfifo_exact.py
```
Full results, hashes, and witness digests: `experiments/multibank_kfifo_exact.json`.
