# N1048 Plan: Direct Exhaustive Affine-Deck and Arbitrary-Deck H5-Horizon Test of Compact R3 Space-Trigger Ciphers

## Context and Motivation
`N1047` showed that the minimal two-line zero-homophony cipher `R3` (`c_t = P_t[p_t]`, `p_t in 0..36`, `P_{t+1} = P_t o (G if p_t == 0 else R_s)`, external `raw[0]`) is the cleanest compact non-deck rule reproducing `data/corpus.json`'s joint fingerprint (`body_lag1 == 0`, `distinct = 83`, flat `IC_34 = 0.0115`, `col_IC = 0.0215`, `16/16` exact `E1/W1` + `E4/E5` re-syncs with median `26` cells, and `11..14/16` full-valid planted `H3/H5/H1` anchors).

Before attempting arbitrary-key (`83!`) language-guided optimization for `R3`, we run two **fast, exact, solver-free tests** directly on `data/corpus.json` (`1,036` full / `1,027` body cells, zero-based, header-inclusive, half-open intervals) across **six concrete, 1-line, non-affine developer space-shuffles `G`** and **all ten universal-no-double strides `s in 37..46`** (where `R_s(x) = (x + s) % 83` maps `0..36` disjointly from `0..36`):

## Six Concrete Non-Affine Space Triggers `G` (each guarantees `0 not in G[0..36]`)
1. `G_SWAP01`: `R_s o swap(0, 1)` (minimal 2-card swap + rotation; generates `S_83`).
2. `G_REV37`: `R_s o reverse_prefix(37)` (reverse active 37-slot window + rotation; generates `A_83`/`S_83`).
3. `G_REV_TAIL`: `rev_tail(41) o R_s` (fixes `0..40`, reverses `41..82`, applied after `R_s`; since `0 not in R_s[0..36]` and `0` is fixed, `0 not in G[0..36]` for all `s in 37..46`; non-affine).
4. `G_FARO82`: `out_faro_1_to_82 o R_s` (out-faro shuffle on `1..82` fixing `0`, applied after `R_s`; guarantees `0 not in G[0..36]` for all `s in 37..46`; non-affine).
5. `G_MONGEAN`: `R_s o mongean_83` shifted so `0` lands outside `0..36` (explicitly: `(mongean_83(x) + 37) % 83`? Better: `R_s o perm` where `perm = mongean_83` followed by cyclic shift sending `perm^-1(0)` outside `0..36` — explicitly defined and frozen as `G_MONGEAN(x) = (mongean_83(x) + s_shift) % 83` with `s_shift = (83 - mongean_83(0) + 41) % 83`, wait: `mongean_83(0) = 41`, so `0 not in mongean_83[0..36]`? Let's verify in `run.py`! In standard Mongean shuffle on `0..82` (`[82,80,...,2,0,1,3,...,81]`), `0` is at index `41`, so `0 not in mongean_83[0..36]` AUTOMATICALLY! Zero shift needed!).
6. `G_INV83`: `(inv83(x) + s) % 83` where `inv83(0) = 0`, `inv83(x) = x^-1 mod 83` for `x != 0` (since `inv83(0) = 0`, `(inv83(x) + s) % 83 == 0` iff `inv83(x) == 83 - s`; we verify directly whether `0` falls in `G_INV83[0..36]` and define `G_INV83(x) = R_s(inv83(x))` — note if `inv83(x) = 83 - s` has `x < 37`, that's only `0 == G_INV83(x)` for 1 value of `x`; to guarantee `0 not in G_INV83[0..36]` cleanly for every `s in 37..46`, we use `G_INV83(x) = (inv83(x) + 41) % 83`? Wait: `inv83(x) = 42` has `x = 2`! Instead use `G_INV83(x) = (inv83((x + 41) % 83) + 41) % 83`? Even simpler and cleaner: `G_INV83(x) = inv83(R_s(x))`! Since `R_s[0..36] = [s..s+36]` NEVER contains `0` for `s in 37..46`, `inv83(R_s(x))` NEVER equals `0` on `0..36`!! Clean, 1-line, exact!).

## Part A: Exhaustive Affine-Initial-Deck `R3` Screen (NO Plaintext-Equality Hypotheses)
- Scope: Common body reset `P_0[x] = (a*x + b) % 83` (`a in 1..82`, `b in 0..82`, `6,806` decks) × `6` concrete `G` × `10` strides `s in 37..46` = **`408,360` exact keys**.
- Test: Deterministic decoding of `data/corpus.json` (`1,027` body cells, `raw[0]` external). A key is rejected immediately at the first cell where `p = P_t^{-1}[c_t] >= 37`, recording exact failure panel, position, and out-of-range value `p`.
- Calibration: `12` fresh planted 37-char English corpora (`2` per `G`, random affine `P_0` and `s in 37..46`), verifying **100% unique true-key recovery** on training prefix `E1..E4` and **100% exact decoding** on held-out `W4, E5`.
- Controls: `16` global `0..82` relabeling controls (same `408,360` key screen per control; note global relabelings break affine `P_0`, providing a matched negative sanity check).

## Part B: Arbitrary-`P_0` (`S_83`) Exact Short-Horizon `H5` Embedding Audit
- Scope: **Arbitrary initial deck `P_0 in S_83`** (NO affine `P_0` restriction!), common state at `pos 25` (where `W1[1:25) == E2[1:25)` diverge), assuming `H5` (`W1[29:57) ~ E2[34:62)`, 21 edges) reflects identical plaintext in `R3`.
- Between `pos 25` and `W1[29]` (`4` cells) and `E2[34]` (`9` cells), there are exactly `2^4 * 2^9 = 8,192` binary space/non-space patterns `(pat_w1, pat_e2)`.
- For EVERY `(G, s, pat_w1, pat_e2)` (`6 * 10 * 8,192 = 491,520` exact permutations `M = W_9 o W_4^{-1}`), test the exact necessary **directed-graph/cycle-decomposition embedding** of `H5`'s 21 observed partial-bijection edges into `M`:
  - Every cycle of length `L` in `H5` must map to a cycle of exact length `L` in `M` (capacity check),
  - Every maximal directed path of length `L` (with `L+1` vertices) in `H5` must fit as a disjoint arc inside a cycle of length `>= L + 1` in `M`, with no fixed points (`L = 1` cycle) used by any moved vertex of `H5` (exact packing check via integer capacities!).
- Calibration: Verify on the `12` planted positives (where `W1[29:57) == E2[34:62)`) that the true `(G, s, pat_w1, pat_e2)` ALWAYS passes the exact `H5` embedding test!

## Falsifiers & Stop Rules
- Part A falsifier: `0 / 408,360` surviving keys certifies exact exclusion ONLY of the stated affine-`P_0` × 6-concrete-`G` × `s in 37..46` × `K = 37` × external-`raw[0]` family (not arbitrary `P_0 in S_83` or other `G`).
- Part B falsifier: `0 / 8,192` surviving space patterns for a given `(G, s)` certifies exact conditional exclusion of `(G, s)` for **ANY `P_0 in S_83`** under the `H5` equal-plaintext + common-`pos25` premise. Any surviving `(G, s)` remains OPEN (not a key or plaintext claim).
- Runtime budget: `< 60` seconds. No retries or parameter changes after viewing results.
