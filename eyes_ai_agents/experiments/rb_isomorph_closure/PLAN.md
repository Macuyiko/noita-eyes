# N776 Plan: R-B Homophone Closure Under H1/H3/H5/E1-E2 and Full Re-Sync Horizon Audit

## Context and Motivation
`N775` showed that under non-front equivariant deck updates (`MTB_k1`, `ROT1_SWAP_k1`), `E1/W1[37:50)`'s exact 13-cell literal re-sync occurs `0/16` times for distinct-word bursts vs `16/16` times for homophone-only bursts (`R-B`). Closing the 18 differing burst pairs in `E1/W1[25:37)` and `E4/E5[21:38)` yielded 65 classes (`6` triples, `6` pairs, `53` singletons) and `11` adjacent same-class pairs.

This quick (`< 1s`) structural test resolves two exact questions on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; retrospective):
1. **Closure of `R-B` with `H3`, `H5`, `H1`, and `E1[29:50)~E2[34:55)` (`Hypothesis C1`):**
   If `R-B`'s 65 homophone classes are preserved by the observed isomorph maps (`u ~ v => phi_w(u) ~ phi_w(v)` for `H5: W1[29:57)->E2[34:62)`, `H5_E1: E1[29:50)->E2[34:55)`, `H1: E2[39:71)->E2[74:106)`, and `H3: E4[68:102)->W4[71:105)`), plus cross-alignment equality `(W1[t], E1[t])` inside `[29:50)`, does the equivalence relation:
   - remain cleanly partitioned (e.g. `>= 26` or `>= 37` classes, consistent with homophony), **or**
   - collapse into a giant component (directly falsifying `C1` static class-equivariance)?
   Test incremental subsets: `R-B + H5 + H5_E1`, `R-B + H5 + H5_E1 + H1`, and `R-B + all (H5, H5_E1, H1, H3)`.
2. **Full-panel re-sync horizon beyond `pos 50` (`E1/W1`) and `pos 42` (`E4/E5`):**
   Check all remaining positions of `E1` vs `W1` (`[50:99)`), `E4` vs `E5` (`[43:114)`), and `E4` vs `W4` (`[20:119)`) for any literal matches of length `>= 2`, and verify against the `32` `N770` Euler controls whether `E1/W1` and `E4/E5` literal sharing ends completely after `[1:50)` / `[1:43)`.

## Falsifier / Stop Rules
- Pure exact Union-Find / equality audit on `data/corpus.json`; no key fitting or plaintext claims.
- If `R-B + H5 + H5_E1` or `R-B + all` collapses `0..82` below `26` classes (or merges a large fraction of `0..82` into one component), then `C1` (static class-preserving `R-B` across those isomorphs) is falsified.
- Runtime budget: `< 10` seconds.
