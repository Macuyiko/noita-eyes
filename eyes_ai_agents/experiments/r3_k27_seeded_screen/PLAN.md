# N1050 Plan: Exact K=27 All-Universal-Stride Affine and Seeded-PRNG Initial-Deck Screen for Compact R3

## Context and Motivation
`N1048` excluded `408,360` affine-`P_0` keys for `K = 37, s = 37..46`, while `N1049` showed that under `R3` (`c_t = P_t[p_t]`, `P_{t+1} = P_t o (G if p_t == 0 else R_s)`, external `raw[0]`), the **`K = 27`** universal-no-double strides (`s = 27..56`, especially `s = 29, 31, 34` and their mirrors) match `data/corpus.json`'s `lag 1..8` profile far better than `K = 37, s = 38..41`.

Before moving to heuristic `83!` annealing (`Option A`), we run an **exact, solver-free, zero-PT-equality-hypothesis screen** across all **`30` universal-no-double strides `s = 27..56`** (`d_1(s) >= 27 > 25`), **`6` concrete 1-line non-affine space triggers `G`** (each verified `0 not in G[0..26]` and non-commuting with `R_s`), and **two exact structured initial-deck families**:

## Six Concrete Non-Affine Space Triggers `G` (`K = 27`, `s in 27..56`)
1. `G_SWAP01`: `R_s o swap(0, 1)`
2. `G_REV27`: `R_s o reverse_prefix(27)`
3. `G_REV_TAIL`: `rev_tail(27) o R_s` (fixes `0..26`, reverses `27..82`)
4. `G_FARO82`: `out_faro_1_to_82 o R_s` (fixes `0`)
5. `G_MONGEAN`: `[82, 80, ..., 2, 0, 1, 3, ..., 81]` (`0` at index `41`)
6. `G_INV83`: `inv83(R_s(x))`

## Part A: Exhaustive Affine Initial Decks (`1,225,080` Exact Keys)
- Scope: `P_0[x] = (a*x + b) % 83` (`a in 1..82`, `b in 0..82`, `6,806` decks) × `6` triggers `G` × `30` strides `s in 27..56` = **`1,225,080` keys**.
- Test: Deterministic decoding of `data/corpus.json` (`1,027` body cells, external `raw[0]`, common body reset). Any key producing `p >= 27` is provably rejected at that exact `(panel, pos, bad_p)`.

## Part B: Exhaustive 16-Bit Park-Miller Fisher-Yates Initial Decks (`23,592,600` Exact Keys)
- Scope: Park-Miller LCG (`state = (16807 * state) % 2147483647`, `seed in 1..65535`) generating an 83-element deck via Durstenfeld/swap-last Fisher-Yates (`for i in range(82, 0, -1): state = (16807 * state) % 2147483647; j = state % (i + 1); swap(a[i], a[j])`), in **both** orientations (`orient = 0`: forward `a`, `orient = 1`: reversed `a[::-1]`, `131,070` decks) × `6` triggers `G` × `30` strides `s in 27..56` = **`23,592,600` keys**.
- Exact lossless pre-filter: `p_0 = P_0^-1[66] < 27` eliminates `~56/83` of decks before `(s, G)` branching; for `p_0 != 0`, `p_1 = (P_0^-1[5] - s) % 83 < 27` eliminates `~56/83` of `(deck, s)` pairs before `G` branching. Every surviving `(deck, s, G)` is checked exactly across all 9 panels.

## Calibration & Controls
- **Part A calibration:** `12` fresh planted 27-char English corpora (`2` per `G`, random affine `P_0`, random `s in 27..56`), verifying **100% unique true-key recovery** on `E1..E4` and **100% exact decoding** of held-out `W4, E5`.
- **Part B calibration:** `6` fresh planted 27-char English corpora (`1` per `G`, random `seed in 1..65535`, random orientation, random `s in 27..56`), verifying **100% unique true-key recovery** across all `23,592,600` keys on `E1..E4` and **100% exact decoding** of held-out `W4, E5`.
- **Controls:** `8` global `0..82` relabeling controls run through Part A (`1,225,080` keys each) and `4` through Part B (`23,592,600` keys each).

## Falsifiers & Stop Rules
- `0` survivors certifies exact exclusion ONLY of the named structured-`P_0` × 6-concrete-`G` × `s in 27..56` × `K = 27` × external-`raw[0]` scopes (not arbitrary `P_0 in S_83`, other PRNGs/triggers, or homophonic `R1`).
- Runtime budget: `< 60` seconds. Independent `check.py` (no imports from `run.py`) verifies hashes, planted recoveries, deepest-failure certificates, and independent literal replay of both Part A and Part B.
