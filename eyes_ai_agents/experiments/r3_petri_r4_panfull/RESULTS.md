# Petri R4 Pan-Full Accumulation-Threshold R3 Sweep & Unknown-B SA Calibration (N1264)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Part 1 — Petri `R4` "Pan-Full" Accumulation-Threshold Trigger (`docs/RS02_creator_code_other.md` `R4`/`D9`):**
  - **Model:** Maintain word-letter counter `w` (resets to `0` on space `p == 0`, applying `R^s` or `ID` on space). On ordinary letters (`w += 1`), fire `P <- P o B` when `w % L == 0` (repeating pan-full) or `w == L` (once per word), else `P <- P o R^s`. Arbitrary unknown `P_0 in S_83`, looping over all initial `w0` at pos 25, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` replay (`500k` cap).
  - **Planted Calibrations:** `L=3 mod=True sp_id=False` (`209` nodes, `1` leaf) and `L=4 mod=False sp_id=True` (`737` nodes, `5` leaves) on `R^35 + MONGEAN_0, K=27` -> **both recovered `status=1`**.
  - **Real-Corpus Results (`12` configs x `43 B x 82 s` = `42,312` rules, `52.0s`):**
    - Plain `K=27` `mod_repeat` (`L=2, 3, 4, 5`, space->`R^s`): **`14,104 NO, 0 SAT, 0 CAP`** (`3,526` each).
    - Plain `K=27` `once` (`L=3, 4`, space->`R^s`): **`7,052 NO, 0 SAT, 0 CAP`**.
    - Plain `K=27` `mod_repeat` (`L=3, 4`, space->`ID`): **`7,052 NO, 0 SAT, 0 CAP`**.
    - Plain `K=37` `mod_repeat` (`L=3, 4`, space->`R^s`): **`7,050 NO, 0 SAT, 2 CAP`**.
    - `OMIT_PREV K=27` `mod_repeat` (`L=3, 4`, space->`R^s`): **`7,050 NO, 0 SAT, 2 CAP`**.
    - Total: **`42,308 NO, 0 SAT, 4 CAP`**.
- **Part 2 — Planted Capability Calibration for Arbitrary Unknown `B in S_83` Simulated Annealing:**
  - **Gate 1 (Known `P_0`, known `z`, completely random unknown `B in S_83`, 200 isomorph edges):** SA recovered exact random `B` to **`0 / 200` error in `1.40s`** (`127,490` steps), proving that once `P_0` is known, arbitrary `B in S_83` is smoothly recoverable.
  - **Gate 2 (Both `P_0` AND `B` completely random unknown in `S_83 x S_83`, even with known `z`, 6-panel 600-char topology):** SA stalled at `best_E = 1132..1177` (vs `0`) over `150k` steps across 3 trials—establishing an honest capability boundary against blind joint `(P_0, B)` annealing without anchoring `P_0` or `B`.
