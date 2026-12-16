# N1050: Exact K=27 All-Universal-Stride Affine and Seeded-PRNG Initial-Deck Screen for Compact R3

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; zero-based, header-inclusive, half-open intervals; external `raw[0]`, common body reset, `K = 27`, NO plaintext-equality hypotheses). Tested across **all 30 universal-no-double strides `s = 27..56`** and **six concrete 1-line non-affine space triggers `G`** (`G_SWAP01`, `G_REV27`, `G_REV_TAIL`, `G_FARO82`, `G_MONGEAN`, `G_INV83`).

Independent auditor `check.py` (without importing `run.py`) independently verifies all `1,225,080` affine keys and all `23,592,600` Park-Miller Fisher-Yates keys on `E1` using literal forward-state `P_t` replay after lossless `t = 0, 1, 2` filtering, plus both deepest-failure certificates (`AuditSHA256=07a19590f7fd35bc906510ee9d78979f46842875c43eedcb4692a0eb4471bc78`).

## Calibration (`18` Fresh Planted 27-Char English Positives)
- **Part A (`12` affine plants, 2 per `G`):** `12/12` recover the exact true `(G, s, a, b)` from training `E1..E4` (`11/12` unique survivor `1`; `1/12`, `G_SWAP01` seed `105000`, yields `3` survivors due to two reflection-gauge twins when `'z'`/`p=26` never triggers `swap(0, 1)`) and decode `100%` of held-out `W4, E5`.
- **Part B (`6` Park-Miller Fisher-Yates plants, 1 per `G`):** `6/6` **uniquely** recover the exact true `(G, s, seed, orient)` (`total_survivors = 1` out of `23,592,600` keys) from training `E1..E4` and decode `100%` of held-out `W4, E5`.

## Exact Exhaustive Results on `data/corpus.json` (`24,817,680` Keys Total)

| Family | Exact keys tested | `t = 0` deck survivors | Actual survivors | Deepest failure on `data/corpus.json` | Controls (`0` survivors) |
|---|---:|---:|---:|---|---|
| **Part A:** Affine `P_0[x] = (a*x + b) % 83` | `1,225,080` | `2,214 / 6,806` | **`0`** | `G_INV83, s=32, a=54, b=73` at `E1[12]` (`bad_p = 73`) | `8/8` (`0` each) |
| **Part B:** 16-bit Park-Miller FY (`seed 1..65535`, both orientations) | `23,592,600` | `42,699 / 131,070` | **`0`** | `G_REV_TAIL, s=36, seed=57390, orient=1` at `E1[15]` (`bad_p = 53`) | `4/4` (`0` each) |

## Scope & Conclusions
- **Exact scoped exclusion:** Excludes ONLY `R3` (`c = P[p]`, `p in 0..26`, external `raw[0]`, common body reset) with `s in 27..56`, `G in {G_SWAP01, G_REV27, G_REV_TAIL, G_FARO82, G_MONGEAN, G_INV83}`, and `P_0` in either the `6,806` affine decks or the `131,070` 16-bit Park-Miller Durstenfeld Fisher-Yates decks (forward or reversed).
- **Still open:** Arbitrary initial decks `P_0 in S_83` (Option A: calibrated unknown-`P_0` language-guided recovery gate), other PRNGs / keyword decks, other triggers `G`, homophonic `R1`, or alphabets `K > 27`.

## Verification
- Commands:
  - `uv run --no-project python -B experiments/r3_k27_seeded_screen/run.py`
  - `uv run --no-project python -B experiments/r3_k27_seeded_screen/check.py`
- `ResultSHA256=2d41962047fc68b1d275bac204b61a7c50644167fbf4b633795146af6bf18f86`
- `AuditSHA256=07a19590f7fd35bc906510ee9d78979f46842875c43eedcb4692a0eb4471bc78`
