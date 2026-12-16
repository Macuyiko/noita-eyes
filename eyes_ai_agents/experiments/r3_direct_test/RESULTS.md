# N1048: Direct Exhaustive Affine-Deck and Arbitrary-Deck H5-Horizon Test of Compact R3 Ciphers

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; zero-based, header-inclusive, half-open intervals; external `raw[0]`). Tested across six concrete 1-line non-affine space-trigger shuffles `G` (`G_SWAP01`, `G_REV37`, `G_REV_TAIL`, `G_FARO82`, `G_MONGEAN`, `G_INV83`, each guaranteeing `0 not in G[0..36]` and non-commutation with `R_s`) and all ten universal-no-double strides `s in 37..46` for `K = 37`.

Independent auditor `check.py` (without importing `run.py`) literally verifies all `408,360` affine-`P_0` keys on `E1` body (`0` survivors, deepest failure at `E1[15]`), verifies the exact `H5` directed forest, and independently re-checks `98,304` Part B tuples plus negative packing fixtures (`AuditSHA256=e7244ffcfecca2baf16bf7bc02d77643e2e780e2dc9a32cf655e4a488aa66f11`).

## Calibration (`12` Fresh Planted 37-Char English Positives, 2 per `G`)
- **Part A:** `12/12` uniquely recover the exact planted `(G, s, a, b)` from training panels `E1..E4` (`0` false positives across `408,360` keys) and decode 100% of held-out `W4` and `E5`.
- **Part B:** `12/12` satisfy the exact conjugate identity `P_25 o (W_9 o W_4^-1) o P_25^-1` on planted `H5`, and all `8/8` deranged instances pass exact cycle-packing embedding.

## Part A: Exhaustive Affine-`P_0` `R3` Screen (`408,360` Keys, NO Plaintext-Equality Hypotheses)
- **Actual `data/corpus.json`: `0 / 408,360` survivors.** Every tested key fails within **`E1[1:16)`** (deepest failure: `G_SWAP01`, `s=37`, `a=25`, `b=6`, hitting out-of-range `p = 60 >= 37` at `E1[15]`).
- **Matched global-relabeling controls (`16`):** `0 / 408,360` survivors on all `16` controls (confirming zero baseline false positives).
- **Exact scoped exclusion:** Excludes ONLY `R3` (`c = P[p]`, `p in 0..36`, external `raw[0]`, common body reset) with an **affine initial deck `P_0[x] = (a*x + b) % 83`**, stride `s in 37..46`, and `G in {G_SWAP01, G_REV37, G_REV_TAIL, G_FARO82, G_MONGEAN, G_INV83}`. Does **not** exclude arbitrary `P_0 in S_83`, other triggers `G`, homophonic `R1`, or alphabets `K > 37`.

## Part B: Arbitrary-`P_0` (`S_83`) Exact Short-Horizon `H5` Embedding Audit (`491,520` Tuples)
- **Exact directed-graph structure of observed windows (`data/corpus.json`):**
  - `H5` (`W1[29:57)~E2[34:62)`): `21` edges, `35` vertices, **`0` pure cycles**, `14` directed paths of vertex lengths `[4, 3, 3, 3, 3, 3, 2*8]`.
  - `H3` (`E4[68:102)~W4[71:105)`): `27` edges, **`0` pure cycles**, paths `[7, 4, 3, 3, 3, 2*12]`.
  - `H1` (`E2[39:71)~E2[74:106)`): `26` edges, **`0` pure cycles**, paths `[4, 4, 3, 3, 3, 2*13]`.
- **Short-horizon cycle-packing screen across all `2^13 = 8,192` space patterns in `W1[25:29) + E2[25:34)` (`6 * 10 * 8,192 = 491,520` tuples):**

| Trigger `G` | Survivors of `81,920` | Rejected | Unique cycle types (range across `s=37..46`) |
|---|---:|---:|---|
| `G_SWAP01` | `81,920` | `0` | `4..9` |
| `G_REV37` | `81,888` | `32` | `18..71` |
| `G_REV_TAIL` | `81,920` | `0` | `51..227` |
| `G_FARO82` | `81,920` | `0` | `1,998..2,077` |
| `G_MONGEAN` | `81,578` | `342` | `1,832..2,026` |
| `G_INV83` | `80,544` | `1,376` | `187..254` |
| **Total** | **`489,770`** | **`1,750`** | — |

- **Interpretation:** Because `H5` alone is an acyclic forest on `35` of `83` vertices, single-window cycle-packing does **not** strongly constrain arbitrary-`P_0` `R3` models (`99.64%` survival). Testing arbitrary-`P_0` `R3` requires either (a) **joint multi-window / active-window constraints** (coupling `P_0` across `E1/W1/E2` opening + `H5` + `H1`, or exploiting `R3`'s exact within-word `rot_s` relation), or (b) **calibrated language-guided unknown-`P_0` recovery** (simulated annealing / GPU over `P_0` with a fixed compact `G`, evaluated first on planted unknown-`P_0` benchmarks).

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/r3_direct_test/run.py`
  - `uv run --no-project python -B experiments/r3_direct_test/check.py`
- `ResultSHA256=3332d29126a57cab1fdcabcb0b6fd22d9da709a3b4284e69a660b22285571c19`
- `AuditSHA256=e7244ffcfecca2baf16bf7bc02d77643e2e780e2dc9a32cf655e4a488aa66f11`
- Retrospective exact test on `data/corpus.json`; no historical key, plaintext, language, or broad arbitrary-`P_0` exclusion claimed.
