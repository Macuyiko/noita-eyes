# N1237 — Strided Plaintext Slots T(p)=(m*p)%83 & Cluster-1-Free Independent Cluster-2 (E4/W4/E5) R3 Verification

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Part 1 — Strided / Non-Contiguous Plaintext Slots (`T(p) = (m * p) % 83`)
- **Model:** Plain R3 (`U0 = R^s`, `U1 = B`, arbitrary `P0 in S_83`) where letters occupy strided non-contiguous slots `ORD = {(m*p) % 83 : p = 1..26}` and `TRIG = {0}` (conjugating `B` by `MUL_m`, not covered by contiguous-window `ORD={1..26}` solvers; e.g., `m=3, s=1` yields `lag 1 = 0` and `0` intra-word `lag 2`).
- **Grid:** All `m = 2..41` x `16` flagship `B` x `82` strides = `52,480` rules on Cluster-1 (`openD + remW + remE + FastH5 + E1` + full 4-map `H5+W1S+H1+H6` with 1-to-1 slot distinctness, unrestricted spacing).
- **Result:** `NO=52,426, SAT=0, CAP=54` (`162.2s`).

## Part 2 — Cluster-1-Free Independent Cluster-2 (`E4, W4, E5`) Verification
- **Motivation:** Independently verify that no subtle boundary quirk in Cluster 1 (`W1S`/`H5`/`E1`) caused a false exclusion of a compact R3 rule.
- **Model & Topology:** Uses ZERO Cluster-1 data — solely `E4[1:21)==W4[1:21)==E5[1:21)` (`openD`), `W4[21:34)` & `E5[21:33)` with `E4/W4/E5` literal ties at `pos 22, 24`, `M_early: W4[34:67) ~ E5[33:66)`, single-cell transition `W4[67]`, `M_late: W4[68:101) ~ E5[66:99)`, `remW4`, `remE5`, and joint `M_early + M_late` 1-to-1 slot distinctness (`no_adj=True, max_wlen=12`, `node_cap=300,000`).
- **Calibration:** Planted Cluster-2 `K=27, R17 + MONGEAN_0` witness recovered `status=1` in `78` nodes (`4` leaves).
- **Results on `data/corpus.json` (`43 B x 82 s = 3,526` rules per run):**
  - `C2_PLAIN K=27`: `NO=1,955, SAT=0, CAP=1,571` (`175.6s`).
  - `C2_PLAIN K=37`: `NO=636, SAT=0, CAP=2,890` (`211.1s`).
  - `C2_OMIT K=27`: `NO=1,471, SAT=0, CAP=2,055` (`170.0s`).
  - `0` hits independent of Cluster 1 (`CAP` rules remain `UNRESOLVED` on Cluster 2 alone; Cluster 1 already resolved them at `K=27/37`).

## Revisit Condition
`CAP` rules (`54/52,480` strided; Cluster-2 caps without `H3` pruning) remain `UNRESOLVED`. Non-affine scattered plaintext slot sets `T`, arbitrary unknown `B in S_83`, and wider `K` remain open.
