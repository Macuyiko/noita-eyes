# Arbitrary-deck (`S_83`) compact R3 rule screen on Cluster 1 (`W1`/`E2`)

Written before any code execution or Eyes evaluation. All 1,036 Eyes symbols
were previously exposed; every target check is retrospective. Coordinates are
zero-based, header-inclusive, half-open intervals on `data/corpus.json`.

## Model (hypothesis, not a fact about the Eyes)

Single-trigger, zero-homophony R3 deck cipher with an **arbitrary unknown
starting permutation `P0 in S_83`**:

    c_t = P_t[h_t],  h_t in [0, K)
    P_{t+1} = P_t o A   if h_t in [1, K)    (ordinary rotation: A[i] = (i + s) % 83)
    P_{t+1} = P_t o B   if h_t == 0         (trigger permutation B in S_83)

Convention: `new[i] = old[U[i]]`. Common body reset at raw 1 (`raw[0]`
external). Decoding is deterministic, so reversibility is automatic.

## Cluster-1 alignment premises (hypotheses, staged separately)

Because `W1[1:25) == E2[1:25)` literally, common reset implies `W1` and `E2`
share one deck `Q = P_25` immediately before raw 25. Every gap is left
completely free as private binary flags (no single-insertion premise):

- **Private fork:** `W1[25:29)` (4 cells, 16 flag words) and `E2[25:34)`
  (9 cells, 512 flag words) — at most 8,192 pairs.
- **Premise P1 (`H5` only):** identical head words on `W1[29:57) ~ E2[34:62)`
  (28 cells, 21 edges, `R=7`).
- **Premise P2 (`H5 + W1S`):** P1 plus identical head words on the `W1`
  self-repeat `W1[33:66) ~ W1[63:96)` (33 cells, 27 edges, `R=6`, period 30,
  3-cell overlap `W1[63:66)`). The gap `W1[57:63)` is 6 free binary flags.
- **Held-out cross-check (on any physical P2 survivor):** verify `H1`
  (`E2[39:71) ~ E2[74:106)`, 32 cells, `R=6`), full `W1[1:103)` and
  `E2[1:118)`, and then all remaining panels (`E1, W2, E3, W3, E4, W4, E5`)
  from the recovered raw-1 deck `P0`.

Note on monotonicity in `K`: for a fixed `(s, B)`, every valid decode at
width `K1` is also valid at any `K2 > K1` (head 0 is unchanged and
`[1, K1) subset [1, K2)`). A negative result at `K` therefore excludes all
smaller widths `<= K` for the same `(s, B)`.

## Exact search method (no language model, no alphabet order)

For each candidate `(s, B, K)`:
1. Precompute exact single-card unary domains at every position: forward from
   `W1[1:25)` (`openD`), and backward from full `W1[29:103)` and `E2[34:118)`.
2. Enumerate all `16 * 512 = 8,192` fork pairs `(m_w, m_e)`. Each fixes
   frames `F_W, F_E` and the exact `H5` relative map `H5_map = F_E o F_W^-1`.
   Intersect private, opening, and future unary domains and propagate arc
   consistency on all 21 `H5` edges.
3. For each surviving fork pair, run exact DFS over the 28 `H5` flags
   (`W1[29:57)`), propagating `H5` arcs and single-card unary bounds at every
   step.
   - Under P2, also enforce `W1[63:66)` overlap flags equal to `W1[33:36)`
     once `t >= 4`, and at `t = 28` branch over the 6 gap flags `W1[57:63)`
     (<= 64). Each leaf fixes `H_W1 = F_{W,63} o F_{W,33}^-1` and tests the
     coupled `H5 + W1S` 57-vertex graph (component orbit consistency + full
     arc consistency + physical 83-card deck packing + full replay of
     `W1[1:96)` and `E2[1:62)`).
4. Any surviving rule with a physical deck is checked against `W1[1:103)`,
   `E2[1:118)`, `E1[1:99)`, and `W2..E5`.

## Calibration gate (must pass before any Eyes sweep)

1. **Tiny literal oracle:** exhaustively verify the exact solver against
   brute-force deck enumeration on miniature instances (both positive and
   negative).
2. **Four fresh arbitrary-deck Cluster-1 plants** matching the exact Eyes
   Cluster-1 opening, `H5`, `W1S`, and `H1` structure and panel lengths:
   - Plant 0: `MONGEAN`, `s=37`, `K=37`
   - Plant 1: `FARO82`, `s=37`, `K=37`
   - Plant 2: `INV83`, `s=31`, `K=27`
   - Plant 3: `REV_TAIL`, `s=29`, `K=27`
   Require 4/4 physical recovery of a valid deck on the true rule (retaining
   the generating fork pair and full schedule).
3. **Discrimination & speed calibration:** run 40 *wrong* compact rules
   against the plants under P1 (`H5` only) vs P2 (`H5 + W1S`), measuring
   wall time per rule and false-positive rate. This decides whether P1 alone
   discriminates or P2 is required, and sets the Tier 3 catalog size before
   touching the Eyes.
4. **Invariance control:** verify identical counts on a global random
   relabeling of the Eyes symbols.

## Sweep tiers (only if calibration passes)

- **Tier 1 (N1067 unresolved arbitrary-deck grid):** all 173 remaining
  maximal-window `(family, s, K)` settings from `experiments/r3_schedule_grid`
  (`REV_TAIL`, `FARO82`, `MONGEAN`, `INV83`), plus all 10 `K=37` universal-no-double
  strides (`s=37..46`) and 15 `K=27` strides (`s=27..41`) for those 4 triggers.
- **Tier 2 (Broad N1170 core catalog, arbitrary `P0 in S_83`):** compact
  dense operations from `experiments/letter_blind_enum/ops.bin` (faro, faro82,
  Mongean, milk, Josephus, pile deals, powers, exponentials, reversals,
  affine triggers) in forms `X`, `A o X`, `X o A` satisfying universal
  no-double (`0 not in B[0..K-1]`) and non-commutation, sized to fit within
  the budget below.

## Tier 2 scope frozen after Tier 0 calibration and Tier 1 (before Tier 2 run)

Tier 0 passed: 24/24 miniature exhaustive-oracle instances matched 100%,
4/4 full arbitrary-deck Cluster-1 plants recovered exact true fork pairs
under P2 (`H5 + W1S`), and 0/80 wrong-rule tests produced a false positive
under P2 (versus 64/80 under P1 `H5` alone). P2 is therefore selected.
Tier 1 completed all 421 rules on the Eyes in 17.93 s (`NO=421, SAT=0,
CAP=0`, identical on global relabeling).

Frozen Tier 2 catalog (deduplicated `(K, s, B)` tuples, all `A o B != B o A`,
all run under P2 `H5 + W1S` with `nodeCap = 100,000,000`, `secCap = 30.0` s,
12 threads):

- **Tier 2A (`K=37`, `s in 37..46`, all 1,493 N1170 core ops × 3 forms,
  universal no-double `0 not in B[:37]`):** 24,226 distinct rules (excludes
  every width `<= 37` for each `(s, B)` that returns `NO`).
- **Tier 2B (`K=27`, `s in 27..56`, all 609 dense core ops × 3 forms,
  universal no-double `0 not in B[:27]`, minus those already in Tier 2A):**
  25,761 additional distinct rules.
- **Tier 2C (`K=37`, `s in 37..46`, all 609 dense core ops × 3 forms,
  incidental no-double allowed, minus Tier 2A):** 7,708 additional distinct
  rules.

Total Tier 2: **57,695** distinct rules with completely arbitrary `P0 in S_83`.
Global relabeling invariance control: run on a deterministic 500-rule
stratified sample across Tier 2A/2B/2C (plus any `SAT` or `CAP` rules).
Every `SAT` hit is replayed literally and checked for full-corpus extension
(all nine panels) and `H1` (`E2[39:71) ~ E2[74:106)`) consistency.

## Budget and stop rules

- At most 12 CPU threads (leaving headroom on this 24-thread workstation).
- Per-rule time/node cap in the sweep (calibrated after Tier 0; default 20 s
  or 50M nodes per rule). Any capped rule is reported as `UNKNOWN`, NEVER as
  excluded.
- Total wall budget: ~1–2 hours across all tiers.
- Independent audit: replay every physical survivor (and every plant witness)
  with a separate Python codec, and cross-check sampled negative rules with a
  second independent implementation or reversed-direction projection.
- Zero survivors excludes only the exact enumerated `(s, B, K)` scope under
  the stated Cluster-1 premises (`H5` / `H5+W1S` equal heads, common raw-1
  body reset, single trigger at head 0). It does not exclude homophones,
  multi-trigger rules, or non-equal-head interpretations of Cluster 1.
