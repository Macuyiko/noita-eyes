# 1-Bit Word-Parity Toggle R3 Sweep (N1259)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** 1-bit word-parity toggle R3 (`par in {0, 1}`, flipping `par ^= 1` on every space `z = 1`) with **ARBITRARY UNKNOWN `P_0 in S_83`**, looping over both initial parities `par0 in {0, 1}` at pos 25, enforcing parity closure on `H5`, `W1S`, `H6`, `H1`, full 4-map strict 1-to-1 slot distinctness, and `W1[63:93)` replay (`max_wlen = 12`, `500k` cap).
- **Modes Tested (`43` catalog `B` x `82` strides = `3,526` rules per mode-regime, `45,838` total):**
  1. `ALT_DIR`: even word -> `R^{+s}`, odd word -> `R^{-s}`, space -> `B`
  2. `ALT_SPACE_BINV`: letters -> `R^s`, even space -> `B`, odd space -> `B^{-1}`
  3. `ALT_SPACE_RS`: letters -> `R^s`, even space -> `B`, odd space -> `R^s` (`B` fires every other space)
  4. `ALT_DIR_BINV`: even word -> `R^{+s}`, odd word -> `R^{-s}`, even space -> `B`, odd space -> `B^{-1}`
  5. `ALT_SPACE_REV`: letters -> `R^s`, even space -> `B`, odd space -> `REV`
- **Planted Calibrations:** `ALT_DIR` (`425` nodes, `1` leaf) and `ALT_SPACE_BINV` (`98` nodes, `1` leaf) on `R^35 + MONGEAN_0, K=27` -> **both recovered `status=1`**.
- **Real-Corpus Results (`38.0s` total):**
  - Plain `K=27` (all 5 modes, `17,630` rules): **`17,630 NO, 0 SAT, 0 CAP`**.
  - Plain `K=37` (all 5 modes, `17,630` rules): **`17,629 NO, 0 SAT, 1 CAP`** (`ALT_SPACE_BINV`).
  - `OMIT_PREV K=27` (3 modes `ALT_DIR`, `ALT_SPACE_BINV`, `ALT_SPACE_RS`, `10,578` rules): **`10,577 NO, 0 SAT, 1 CAP`**.
- **Conclusion:** **`45,836 NO, 0 SAT, 2 CAP`** across all `45,838` 1-bit word-parity toggle rules.
