# Step 1: Trimmed repeat-supported Cluster-1 cores (zero overhang) — arbitrary-deck (`S_83`) R3 screen

Written before running any code or Eyes evaluation. All 1,036 Eyes symbols
were previously exposed; every target check is retrospective. Coordinates are
zero-based, header-inclusive, half-open intervals on `data/corpus.json`.

## Motivation

N1208 and N1209 excluded 79,762 compact R3 rules on Cluster 1 (`W1`/`E2`)
using the full maximal isomorph windows `H5 = W1[29:57) ~ E2[34:62)` and
`W1S = W1[33:66) ~ W1[63:96)`. Auditing those windows shows 13 boundary cells
with **zero repeat support**:
- `H5`: 1 leading (`W1[29]`) + 5 trailing (`W1[52:57)`) = 6 overhang cells.
- `W1S`: 1 leading (`W1[33]`) + 6 trailing (`W1[60:66)`, which also created
  the forced 3-cell self-overlap `W1[63:66)`) = 7 overhang cells.

If even one overhang cell is accidental non-colliding plaintext rather than
part of the repeated phrase, N1208/N1209 could falsely reject a true rule.

## Model and trimmed Cluster-1 premises (`P2_trim`)

Same single-trigger R3 deck cipher (`c_t = P_t[h_t]`, `h_t in [0, K)`,
`P_{t+1} = P_t o (B if h_t == j else R_s)`) with **arbitrary starting deck
`P0 in S_83`** and common body reset at raw 1 (`raw[0]` external).

Trimmed repeat-supported cores (every boundary pair repeats inside its core;
zero overhang; zero self-overlap):
- Private fork: `W1[25:30)` (5 bits, 32 words) and `E2[25:35)` (10 bits,
  1,024 words) — at most 32,768 pairs.
- **`H5_trim`:** `W1[30:52) ~ E2[35:57)` (22 cells, 15 edges, `R=7`).
- **`W1S_trim`:** `W1[34:60) ~ W1[64:90)` (26 cells, 20 edges, `R=6`,
  period 30; `W1[52:64)` is 12 free binary flags, zero overlap).
- **Secondary filter on any `SAT` survivor:** check literal physical replay
  on `W1[1:90)` + `E2[1:57)`, full 9-panel decode, and trimmed `H1` core
  `E2[39:63) ~ E2[74:98)` (`L=24, R=6`).

## Calibration gate (before Eyes evaluation)

1. **Four fresh arbitrary-deck Cluster-1 plants whose overhang cells are
   deliberately DIFFERENT plaintext** (so N1208's full-window premise is
   FALSE on these plants, while `P2_trim` is TRUE):
   `MONGEAN s=37 K=37`, `FARO82 s=37 K=37`, `INV83 s=31 K=27`, `REV_TAIL s=29 K=27`.
   Require 4/4 exact fork recovery and physical replay.
2. **Wrong-rule discrimination:** 40 wrong compact rules (20 at `K=27`, 20 at
   `K=37`) tested against two plants to measure false-positive rate and speed.
3. **Global relabeling invariance control** on the Eyes sweep.

## Eyes sweep scope and budget

If calibration passes with low false-positive rate and tractable speed:
- **Tier 1:** all 421 N1067 + N1048 all-82-stride rules (same exact set as
  N1208 Tier 1, plus `j = K-1` space-last for the 4 flagship triggers).
- **Tier 2 (if speed allows):** stratified/broad dense core operations from
  `ops.bin` at `K=27` and `K=37`.
- Budget: 12 threads, `nodeCap = 100,000,000`, `secCap = 30.0` s per rule.
  Capped rules are reported as `UNKNOWN`, never excluded.
