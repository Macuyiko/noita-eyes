# R3 Back-as-Top (Petri D1), Tamariz/Multi-Power Shuffles & Pre-Step OMIT_PREV (N1253)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Models & Scope (ARBITRARY UNKNOWN `P_0 in S_83`, full Cluster-1 4-map + 1-to-1 distinctness + `W1[63:93)` replay):**
  1. **Back-as-Top (`REV o B o REV`, Petri `D1` `std::vector::back()`), Multi-Power (`FARO^k`, `MONGEAN^k`, `MILK^k`, `PILES^k`, `JOSEPHUS^k`), and Tamariz/Mnemonica-inspired compositions** (`4-faro + rev_half + cut`, etc.): **`355` unique `B` permutations x `82` strides = `29,110` rules/regime**:
     - Plain `K=27`: **`29,110 NO, 0 SAT, 0 CAP`** (`47.29s`).
     - Plain `K=37`: **`29,110 NO, 0 SAT, 0 CAP`** (`109.97s`).
     - `OMIT_PREV K=27`: **`29,108 NO, 0 SAT, 2 CAP`** (`177.08s`).
  2. **Pre-Step `OMIT_PREV`** (`P <- P o U_t`, then emit `P[p_t]` with previous-cipher omission) across all `43` catalog `B` x `82` strides = `3,526` rules/K:
     - `K=27`: **`3,523 NO, 0 SAT, 3 CAP`** (`60.11s`).
     - `K=37`: **`2,699 NO, 0 SAT, 827 CAP`** (`162.99s`, node cap hit on 827 rules).
- **Planted Calibration:** Random arbitrary-deck `P_0 in S_83`, `BACKTOP_MONGEAN_0 + R^35`, `K=27` -> **recovered `status=1`** (`173` nodes).
- **Conclusion:** `90,850` rule-regime combinations refuted (`0 SAT`) across Petri `D1` back-as-top, Tamariz/multi-power `B` families, and `PRE-STEP OMIT_PREV` (`832` total caps, `827` in `PRESTEP_OMIT_K37`).
