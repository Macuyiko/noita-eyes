# N770 Plan: Short-Lag Suppression, Re-Sync Islands, and Pairwise Cyclic Compatibility

## Context and Motivation
`N757`, `N759`, and `N760` establish three high-redundancy non-literal isomorphs in `data/corpus.json`:
- `H3`: `E4[68:102) ~ W4[71:105)` (`L=34, D=27, R=7`, offset `+3`)
- `H5`: `W1[29:57) ~ E2[34:62)` (`L=28, D=21, R=7`, offset `+5`)
- `H1`: `E2[39:71) ~ E2[74:106)` (`L=32, D=26, R=6`, offset `+35`)

Before testing a new homophonic-cooldown or rare-trigger epoch cipher family (`N771`), we freeze this short, solver-free structural audit to resolve three concrete questions using `data/corpus.json` (sole corpus, 1036 symbols, zero-based, header-inclusive, half-open intervals; all data previously exposed, retrospective analysis):

1. **Short-lag suppression (`lag 2` and `lag 3`):**
   `data/corpus.json` has zero adjacent doubles (`lag 1 = 0`), `lag 2 = 5`, `lag 3 = 9`, `lag 4 = 26`. Do `N759`-style anchor-preserving Euler controls (which preserve panel histograms, directed bigrams, zero adjacent doubles, first-4/last cells, global repeated 4-gram counts, protected copied paths, and exact `E4[68:102)`/`W4[71:105)` anchors) already force low `lag 2` and `lag 3`, or are `lag 2 = 5` and `lag 2 + lag 3 = 14` suppressed below the control distribution?
2. **Post-divergence literal re-sync islands:**
   `E1` vs `W1` diverges at `[25:29)` and `[33:37)` yet returns to literal index-aligned identity at `[29:33)` (4 cells) and `[37:50)` (13 cells); `E4` vs `E5` diverges at `[21:25)` and `[28]` yet returns to literal index-aligned identity at `[25:28)` (3 cells) and `[29:32)` (3 cells). Across all 36 panel pairs, how do total post-divergence index-aligned literal run cells (minimum run length 3, and run count) compare against the 32 fresh Euler controls?
3. **Pairwise `N01`/`N276` cyclic-relabeling compatibility without `H2 (E4/E5)`:**
   Does dropping `H2` (`E4[57:90)~E5[58:91)`) rescue `q(c_t) = (s_t + t) mod 83` (fixed shift `delta` = offset difference) or `q(c_t) = (q(c_{t-1}) + s_t) mod 83` (arbitrary per-window shift `D_w`) across `{H1, H3, H5}`, or do `{H3, H5}` and `{H1, H3}` already collide internally?

## Frozen Parameters and Controls
- **Fresh Euler controls:** 32 seeds `770000..770031`, generated using the frozen segment-wise Euler builder (`experiments/isomorph_context_null/run.py`) with `E4[68:102)` and `W4[71:105)` anchored exactly as in `N759` (up to 32 attempts per seed, `changed >= 64`, exact preservation of panel histograms, directed bigrams, first-4/last cells, repeated 4-gram counts, and protected copied paths of length >= 4). No post-generation filtering on lags or re-syncs.
- **Frozen lag metric:** Within-panel counts of `a[i] == a[i+k]` for `k in {1, 2, 3, 4, 5, 6, 7, 8}`, with primary focus on `lag 2`, `lag 3`, and `lag 2 + lag 3`.
- **Frozen re-sync metric:** For each of the 36 panel pairs `(A, B)`, find `first_diff` = smallest index `i >= 1` where `A[i] != B[i]` (ignoring `pos 0` headers). After `first_diff`, count all maximal contiguous runs of length `>= 3` where `A[i] == B[i]` at the same index `i`. Sum total re-sync cells and number of re-sync runs across the 36 pairs (noting pairs are not independent).
- **Frozen cyclic-compatibility check:** Exact connected-component BFS over `Z/83Z` for fixed-offset `q(y) - q(x) = delta (mod 83)` and exact linear elimination over `Z/83Z` (rank/nullity and forced `q(u) == q(v)` collisions) for free-offset `q(y) - q(x) = D_w (mod 83)`, evaluated on `H1`, `H3`, `H5` individually and on all pairs `{H1+H3, H3+H5, H1+H5}` and `{H1+H3+H5}`.

## Calibration (Synthetic Controls)
Before interpreting target values:
1. **Lag calibration:** Construct a synthetic 9-panel sequence with explicit lag-1..3 cooldown avoidance (`lag 1 = lag 2 = lag 3 = 0`) and verify exact lag counts vs. Euler-shuffled counterpart.
2. **Re-sync calibration:** Construct a synthetic panel pair differing at 1 position (`[28]`) followed by a 5-cell re-sync, and verify exact re-sync run/cell extraction.
3. **Cyclic-compatibility calibration:** Construct (a) a valid `q(c) = (s + t) mod 83` pair of windows (`delta = 3, 5`) that passes with zero collisions, and (b) a single-edge conflicting cycle (`delta = 3, 5`) that yields an exact collision certificate.

## Falsifier / Stop Rules
- All measurements are descriptive/structural only; no plaintext, key, or p-value is claimed.
- If `data/corpus.json` `lag 2` and `lag 3` counts fall inside the bulk of the 32 fresh Euler controls, lag-2/3 suppression is **not** an independent cipher signal beyond bigrams/anchors.
- If re-sync cells fall inside the Euler control bulk, post-divergence index alignment is **not** an independent signal beyond copied 4-grams.
- If `{H3, H5}` collides under fixed-offset `q(y) - q(x) = delta` (or free-offset `D_w`), conjugated linear clocks `q(c_t) = (s_t + t) mod 83` (or `N276` `a=1` feedback) are ruled out even for just the two `R=7` isomorphs without `H2`.
- Total runtime budget: `< 60` seconds. No retries or threshold retuning after viewing results.
