# N1348: Word-Reset 2-state machine, refuted with Cluster-1 commutation contradictions

## Model (hypothesis tested)
State is `(Q, a)`, with `Q_0 = P_0` and `a_0 = 0`. At each plaintext symbol `p_t` the machine emits `c_t = Q[(p_t + a*s) % 83]`. On a space (`p_t == 0`) it then sets `Q <- Q o B` and `a <- 0`; on a letter it sets `a <- a + 1`.
Corpus: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf3364…7276`). Coordinates are zero-based, header-inclusive and half-open.

## Deduction (conditional on the model)
Take two copies of the same plaintext that share the same in-word offset. In this model the isomorph map is `M = P_0 B^d P_0^{-1}`, where `d` is the difference in space counts. So every Cluster-1 isomorph map is a power of the same conjugated permutation, and any two of them must commute. This holds for every `B` and every `P_0`.
If the two copies start at different word offsets, that only affects the positions before the first common space. A word has at most 12 letters, so trimming the first 13 positions of every window removes the effect.

## Observation (model-free)
Partial maps come from the solver windows (`extract_c1_arrays`):
- `H5 = W1[29:57)->E2[34:62)`
- `W1S = W1[33:66)->W1[63:96)`
- `H1 = E2[39:71)->E2[74:106)`
- `H6 = W1[60:87)->E2[70:97)`

The original run used the sub-window `W1[60:77)->E2[70:87)` for H6. A sub-window of a valid isomorph is still a valid partial map.

| Start trim | Direct commutation contradictions |
| ---: | --- |
| 0 | 7 (`H5/W1S=2`, `H5/H1=1`, `W1S/H1=3`, `W1S/H6=1`) |
| 5–13 | 3 (`H5/W1S=1`, `W1S/H1=1`, `W1S/H6=1`) |
| 14–15 | 1 (`H5/W1S=1`) |

## Solver cross-check
Planted arbitrary-`P_0` Word-Reset (`s=35`, `MONGEAN_0`): `status=1`. Sweeping 43 catalog `B` × `s in [27..56]` gave `1,290 / 1,290 NO`, `0 SAT` and `0 CAP` (`26.16s`).

## Scope and novelty
- **Excluded:** the Word-Reset machine for every `B in S_83` and every `P_0`, with words of at most 13 letters, on Cluster-1. The catalog-`B` solver result agrees.
- **Not new:** the general statement "the isomorph maps cannot generate an abelian group" was already established by N76, N413 and N604. Here it is only *reproduced*; it is not a new theorem.
- Scripts: `scratch/r3_word_reset_machine.py` and `scratch/n1348_trim_check.py` in the conversation scratch directory.
