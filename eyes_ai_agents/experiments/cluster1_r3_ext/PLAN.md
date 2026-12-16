# Arbitrary-deck (`S_83`) Cluster-1 screen of R3 extensions: non-zero trigger slots, non-cyclic steps, and counter/word-length triggers

Written before any code execution or Eyes evaluation. All 1,036 Eyes symbols
were previously exposed; every target check is retrospective. Coordinates are
zero-based, header-inclusive, half-open intervals on `data/corpus.json`.

## Motivation

N1208 excluded 58,116 compact single-trigger R3 rules on Cluster 1 (`W1`/`E2`)
with completely arbitrary starting decks `P0 in S_83`, zero timeouts, and zero
language assumptions. Three major R3 generalizations remained outside N1208's
exact scope:

1. **Track A — Non-zero trigger slot `j != 0`:** N1208 fixed `j = 0` (space
   first). Placing the trigger at `j = K - 1` (e.g., `"a..z "` or `"a..z0..9 "`)
   or another slot conjugates `B` by `R_j`, which moves almost every non-affine
   operation outside `ops.bin` and was also filtered by `0 not in B[:K]`.
2. **Track B — Non-cyclic normal step `A`:** N1208 fixed `A[i] = (i + s) % 83`.
   Here `A` is a general non-cyclic permutation (affine reflections/multipliers
   or dense core shuffles shifted off the read window).
3. **Track C — Counter / word-length triggers (`R2`: `B(wlen)`) and alternating
   2-phase triggers (`B_0`, `B_1`):** N1047's `R2` matched the Eyes' generative
   fingerprint (flat IC, lag1=0, 16/16 exact re-syncs, noncommuting H3/H5/H1)
   and aligns with the counter-reset / sub-pile-move idiom in `docs/RS02_*`.
   It has never been tested on the Eyes with either structured or arbitrary decks.

## Models and Cluster-1 premises (`P2`: `H5 + W1S`)

All three tracks use an **arbitrary unknown deck in `S_83`**, deterministic
decoding (`c_t = P_t[h_t]`, `h_t in [0, K)`), and the N1208 Cluster-1 equal-head
premises (`H5`: `W1[29:57) ~ E2[34:62)` and `W1S`: `W1[33:66) ~ W1[63:96)`),
with all private gaps (`W1[25:29)` = 4, `E2[25:34)` = 9, `W1[57:63)` = 6) left
completely free:

- **Track A (`j != 0`, `A = R_s`):** common raw-1 body reset (`raw[0]`
  external), `P_{t+1} = P_t o (B if h_t == j else R_s)`.
- **Track B (non-cyclic `A`, `j in {0, K-1}`):** common raw-1 body reset,
  `P_{t+1} = P_t o (B if h_t == j else A)`.
- **Track C1 (counter / word-length trigger `B(wlen)`):** `wlen` counts
  consecutive non-triggers since the previous trigger (`wlen++` on `h_t != j`;
  on `h_t == j`, apply `B(min(wlen, WMAX))` and reset `wlen = 0`). Tested at
  **arbitrary raw-25 fork deck `Q = P_25 in S_83`** (strictly more general than
  raw-1 common reset; enumerates all possible fork counters `c_25 in 0..24`).
  For `H5` and `W1S` to remain single bijections across a trigger, both sides
  must apply equal `B(cW) == B(cE)` at that trigger (tracked explicitly with
  zero unsound pruning).
- **Track C2 (alternating 2-phase trigger `B_0, B_1`):** trigger parity flips
  mod 2 on every trigger (`B_0` on even, `B_1` on odd), tested at arbitrary
  raw-25 fork deck `Q in S_83` over both initial parities `p_25 in {0, 1}`.

Any rule returning `SAT` on `H5 + W1S` is replayed literally and immediately
checked for raw-1 opening feasibility, `H1` (`E2[39:71) ~ E2[74:106)`), `E1`,
and all remaining panels (`W2..E5`).

## Calibration gate (must pass before any Eyes evaluation)

1. **Miniature brute-force oracle (`tiny_oracle.py`):** 100% agreement against
   exhaustive flag + deck enumeration across Track A (`j != 0`), Track B
   (non-cyclic `A`), Track C1 (`B(wlen)`), and Track C2 (2-phase `B_0/B_1`),
   covering both `SAT` and `NO` instances.
2. **Eight fresh full-size arbitrary-deck Cluster-1 plants** (2 per track:
   A `j=36` and `j=13`; B non-cyclic affine and shifted-faro `A`; C1
   `rev_prefix(wlen)` and `swap(0, wlen)` `B(wlen)`; C2 alternating
   `MONGEAN/MONGEAN^-1` and `FARO82/REV_TAIL`):
   - Require 8/8 physical recovery of the exact generating fork pair + counter/
     parity state and full literal replay of `W1[25:96)` and `E2[25:62)` (plus
     `W1[1:25)` for Tracks A/B).
   - Wrong-rule discrimination check (20 wrong rules per track) verifying low/zero
     false-positive rate and calibrating runtime before touching the Eyes.
3. **Global relabeling invariance control:** verified on stratified samples
   across every track (plus all `SAT`/`CAP` rules).

## Catalogs and budget

- **Track A (~14,000 rules):**
  - `A1`: `K=37, j=36, s in 37..46`, all 609 dense core ops × 3 forms
    (`j not in B[:37]`, non-commuting).
  - `A2`: `K=27, j=26, s in 27..56`, 20 canonical dense shuffles/reversals × 3 forms.
  - `A3`: 12 canonical triggers × all `j in 1..36` at `K=37, s in 37..46`
    (`j not in B[:37]`).
- **Track B (~6,000 rules):** non-cyclic normal steps `A` (affine reflections /
  multipliers and shifted dense shuffles `faro`, `faro82`, `mongean`, `milk`,
  `piles`, `josephus`, `pow` with `A[1..K-1]` disjoint `[0, K)`) × compact
  triggers `B` at `K=27` and `K=37`.
- **Track C (~6,000–10,000 rules):**
  - `C1`: concrete authorable `B(wlen)` families (`rev_prefix`, `rev_tail`,
    `swap_j_w`, `move_w`, `piles_w`, `pow_G`, `aff_w`, `rot_rev_w`) across
    `K=27` (`s in 27..41`) and `K=37` (`s in 37..46`), `j in {0, K-1}`.
  - `C2`: alternating 2-phase pairs `(B_0, B_1)` (`(G, G^-1)`, `(G, rev o G)`,
    and all ordered pairs of 10 canonical triggers) across `K=27` and `K=37`.
- **Budget:** 12 threads, `nodeCap = 100,000,000`, `secCap = 30.0` s per rule,
  ~45–60 min total wall time. Capped rules are reported as `UNKNOWN`, never
  excluded. Native exhaustive search results (not DRAT/LRAT proofs).
