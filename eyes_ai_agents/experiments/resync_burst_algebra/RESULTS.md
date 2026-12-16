# N775: Re-Sync Burst Algebra on E1/W1 and E4/W4/E5 vs. Non-Front Cooldown Decks

## Summary
Localized re-sync simulation (`16` seeds `775000..775015`) on `MTB_k1` and `ROT1_SWAP_k1`, plus exact `data/corpus.json` burst/equivalence audit on `E1/W1[25:50)` and `E4/W4/E5[20:50)` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals):

1. **Localized re-sync test (`MTB_k1` and `ROT1_SWAP_k1`, 16 seeds each):**
   - **Distinct-word bursts** (different plaintext at `[25:29)`, `[33:37)`, `[21:25)`, `[28]`, `[32:38)`):
     - `MTB_distinct_bursts`: **0/16** exact `E1/W1[37:50)` (`13`-cell match range `[0, 7]`), `2/16` on `E1/W1[29:33)`, `1/16` on `E4/E5[25:28)`, `0/16` on `E4/E5[29:32)` and `[38:41)`.
     - `ROT1_SWAP_distinct_bursts`: **0/16** exact `E1/W1[37:50)` (`match range [8, 12]`), `9/16` on `E1/W1[29:33)`, `10/16` on `E4/E5[25:28)`, `8/16` on `[29:32)`, `7/16` on `[38:41)`.
   - **Homophone-only bursts** (same plaintext `U(p_t)` with slot perturbation at the burst positions):
     - `MTB_homophone_bursts`: **16/16** exact `E1/W1[37:50)` (`13/13`), `15/16` on `[29:33)`, `16/16`, `14/16`, `16/16` on `E4/E5`.
     - `ROT1_SWAP_homophone_bursts`: **16/16** exact `E1/W1[37:50)` (`13/13`), `13/16` on `[29:33)`, `16/16`, `13/16`, `16/16` on `E4/E5`.
   - Conclusion: Under single-card `MTB` or `ROT1_SWAP` deck updates, `E1/W1[37:50)`'s exact 13-cell literal re-sync does not occur (`0/16`) when `[25:29)` and `[33:37)` have distinct state updates `U(p_t)`.

2. **Actual `data/corpus.json` burst and `R-B` equivalence audit:**
   - Across `E4/W4/E5[20:50)`: `W4[22]=E5[22]=21`, `E4[24]=W4[24]=1`, and `E4=E5` at `[25:28)`, `[29:32)`, `35` (`54`), `[38:41)`, and `42` (`62`).
   - Closing the `18` differing burst pairs (`8` from `E1/W1`, `10` from `E4/E5`) reduces `83` labels to **65 equivalence classes**: 6 triples (`[1,21,44]`, `[4,38,59]`, `[5,58,79]`, `[20,26,51]`, `[25,30,40]`, `[27,29,80]`), 6 pairs (`[11,82]`, `[12,17]`, `[33,77]`, `[49,75]`, `[52,63]`, `[54,65]`), and 53 singletons.
   - Exactly **11 adjacent corpus pairs** fall within the same merged class (including `[49, 75]` at `pos 3` in all six Group-B panels `W2, E3, W3, E4, W4, E5`), consistent with anti-double homophone alternation on repeated letters, rather than hard single-class adjacency impossibility.

## Scope and Limitations
- Diagnostic structural comparison only; no key, plaintext, or language claim.
- The `0/16` distinct-burst result applies specifically to `MTB_k1` and `ROT1_SWAP_k1`; position-keyed (`d >= 22`) or reset/commuting-update ciphers remain open mechanisms for distinct-word re-syncs.

## Verification
- Independent checker (`check.py`, without importing `run.py`): verifies all input/helper/plan/code hashes, independently reconstructs the `18` `R-B` pairs, `65` equivalence classes, `11` adjacent same-class corpus pairs, and `14` `E4/W4/E5` match rows against `data/corpus.json`.
- Commands:
  - `uv run --no-project python -B experiments/resync_burst_algebra/run.py`
  - `uv run --no-project python -B experiments/resync_burst_algebra/check.py`
