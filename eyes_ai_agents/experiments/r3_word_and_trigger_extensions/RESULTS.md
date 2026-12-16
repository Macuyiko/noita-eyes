# N1236 — Word-Reset (Model-7), Rising-Step (Petri R1), Multi-Slot Trigger, and 2-Trigger Arbitrary-Deck Cluster-1 R3 Sweeps

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Models & Calibrations
All four untested arbitrary-deck (`P0 in S_83`) Cluster-1 generalizations were calibrated on fresh planted arbitrary-deck Cluster-1 witnesses (`100%` recovery) before running on `data/corpus.json`:
1. **Multi-slot trigger (`MULTITRIG_m2/m3`):** `TRIG = {0..m-1}`, `ORD = {m..m+25}` (space + punctuation triggering the same `B`, `no_adj=True, max_wlen=12`, full 4-map `H5+W1S+H1+H6` with 1-to-1 slot distinctness; `43 B x 82 s = 3,526` rules each). Calibration: `MULTITRIG_m4` recovered `status=1` (`1.77s`).
2. **Model-7 (`WORD_POS_RESET` + non-commuting `B(wlen)`):** `c_t = P_word[(p_t + s*wpos) % 83]` inside words; on space `P_word <- P_word o B(wpos), wpos <- 0` (both space-at-`wpos` and space-at-`0` conventions). Tested `33` non-commuting `B(wlen)` tables (`B0 o R^L`, `R^L o B0`, `PILES(L+2)` fwd/rev, `REV_PREF((L+1)*c)`, `CUT_REV(L)`) x `82` strides x `2` conventions = `5,412` rules per `K` with strict joint `H5+W1S` 1-to-1 distinctness and `W1[63:93)` replay (`no_adj=True, max_wlen=12`). Calibration: `K=37 s=17 MONGEAN_0_o_RL` recovered `status=1` (`3,375` nodes).
3. **Petri R1 Rising-Step Intra-Word Deck (`RISING_STEP_R1`):** `P_{t+1} = P_t o R^{step(wpos)}` on non-space (`step(w)` = linear `base + delta*w`, exponential `base*2^w`, squares, triangular, Fibonacci), `P_{t+1} = P_t o B` and `wpos <- 0` on space. Tested `119` schedules x `16` flagship `B` = `1,904` rules per `K` at `K=27, 37` (`no_adj=True, max_wlen=12`). Calibration: `base=27, delta=1, K=27` recovered `status=1` (`219` nodes).
4. **2-Trigger R3 (`2-TRIG R3`, `K=28`):** `U0 = R^s` on letters (`2..27`), `U1 = B1` on space (`0`), `U2 = B2` on rare punctuation/newline (`1`), allowing `<= 1` `U2` in `privE` and `<= 2` `U2` in `H5+gapW` (`8` flagship `B1` x `6` `B2` distinct x `18` strides = `810` rules). Calibration: `R17 + MONGEAN_0 + REV` recovered `status=1` (`22,967` nodes).

## Results on `data/corpus.json`
- `MULTITRIG_m2_p12` (`3,526` rules): `NO=3,524, SAT=0, CAP=2` (`16.5s`).
- `MULTITRIG_m3_p12` (`3,526` rules): `NO=3,514, SAT=0, CAP=12` (`30.3s`).
- `MODEL7_PLAIN_STRICT K=27` (`5,412` rules): `NO=5,412, SAT=0, CAP=0` (`32.7s`).
- `MODEL7_PLAIN_STRICT K=37` (`5,412` rules): `NO=5,412, SAT=0, CAP=0` (`2.0s`).
- `MODEL7_OMIT_STRICT K=27` (`5,412` rules): `NO=5,262, SAT=0, CAP=150` (`84.1s`).
- `RISING_STEP_R1 K=27` (`1,904` rules): `NO=1,903, CAP=0`; `1` loose `delta<0` zero-step pairwise leaf (`lin(5,-1) REV_HALF0`) verified `strict_hits=0` under 1-to-1 distinctness + `W1[63:93)` replay.
- `RISING_STEP_R1 K=37` (`1,904` rules): `NO=1,895, CAP=0`; all `9` loose `delta<0` zero-step pairwise leaves verified `strict_hits=0`.
- `2-TRIG R3 K=28` (`810` rules): `NO=795, CAP=0`; all `15` loose `s in {1,2}` pairwise leaves verified `strict_hits=0` under 1-to-1 distinctness + `W1[63:93)` replay.

## Revisit Condition
Scoped to Cluster-1 alignments, prose spacing (`no_adj=True, max_wlen=12`), listed `B`/`B(wlen)`/schedule catalogs, and `CAP` rules remain `UNRESOLVED`. `R3 + B(wlen)` without `wpos` reset, unknown arbitrary `B in S_83`, wider `K`, and more than 2 rare `U2` triggers inside `H5+gapW` remain open.
