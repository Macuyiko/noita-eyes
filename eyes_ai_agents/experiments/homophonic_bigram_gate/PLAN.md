# N1059 Plan: Bigram-Structure Calibration for Flat-IC Homophonic Inner Layers & Gated Target Screen

## Context and Motivation
`N1053` dropped all alphabet caps (`K = 2..83`) and screened `22,224,954` equivalent keys across plaintext-autokey (`F1`), 2-element mod-83 RC4 (`F2`), stationary-spare + rotation (`F3`), and cap-free affine `R3` (`F4`) using unigram IC (`IC`). Unigram IC is mathematically blind to any cipher whose inner layer is **flat-unigram** (`IC ≈ 0.012`), such as an 83-symbol homophonic encoding (`R1` from `N1047`, or a 2-layer homophonic + dynamic cipher).

Before building a coupled homophonic-language solver, this experiment runs a fast, rigorous **calibration gate (Part A)** testing whether **relabeling-invariant bigram metrics** — specifically on the **unique prefix-tree transitions** (stripping duplicate literal opening edges so shared prefixes do not inflate every wrong key equally) — can actually separate the true outer key from `~6,800` wrong keys on `1,027` body cells when the inner layer has flat unigram IC:

## Three Realistic Flat-IC 83-Symbol Homophonic Inner Layers (Part A Calibration)
1. **`H_PROP_RAND`:** Proportional frequency-balanced 83-homophone partition over 27 English chars (`' ': 14, e: 10, t: 7, a: 6, o: 6, i: 5, n: 5, s: 5, h: 4, r: 4, ...`, sum `83`, unigram `IC ≈ 0.012`), picking a **uniform random** homophone (`!= prev_u`) at each step.
2. **`H_PROP_RR`:** Same proportional 83-homophone partition, deterministic **round-robin** per letter (`!= prev_u`).
3. **`H_WPOS_37`:** `N1047 R1`-style 37-char 83-homophone partition (`len >= 2` per char), deterministic **`w_pos % len`** selector (`!= prev_u`).

## Three Compact Outer Families Tested (Identical Keyspaces to `N1053` `F1A`, `F2`, `F3`)
- **`F1A` (Linear plaintext-autokey):** `c_t = (u_t + a * u_{t-1}) mod 83`, all `6,888` keys (`a in 1..82`, `u_{-1} in 0..82` + `raw[0]`).
- **`F2` (2-element mod-83 RC4):** `c_t = (u_t + k_t) mod 83`, all `6,889` distinct stream keys `(k0, k1) in (0..82)^2` (covering both signs by negation bijection invariance of bigram metrics).
- **`F3` (Stationary-spare + fixed rotation):** All `82` feasible spares × `82` rotations = `6,724` quotient pairs (covering all `22,054,720` affine reserve orders on `Z_82`, since `a*u + b mod 82` is a bijection preserving all bigram counts and `MI_2` identically!).

## Relabeling-Invariant Bigram Metrics (Evaluated on Non-Redundant Unique Body Transitions)
Because shared literal prefixes (`E1/W1/E2[1:25)`, `W2..E5[1:6)`, `E3..E5[1:10)`, `E4/W4/E5[1:21)`) map identically under every common-reset key, we fix the exact **921 unique prefix-tree transitions** (skipping only the second/third copies of identical shared opening edges `E1==W1==E2[1:25)`, `W2..E5[1:6)`, `E3..E5[1:10)`, `E4/W4/E5[1:21)` — total `1,018 - 97 = 921` unique directed body bigrams!). On those `921` transitions, measure:
1. **`R2_uniq`** = `921 - distinct_bigrams` (total repeated directed bigrams; fast integer counter!),
2. **`MI2_uniq`** = empirical bigram mutual information `I(U_{t-1}; U_t)` in bits,
3. **`Hcond_uniq`** = empirical conditional entropy `H(U_t | U_{t-1})` in bits (lower is more structured!).

## Frozen Calibration Gate & Gated Part B Target Screen
- **Part A (9 planted calibration cases = `3` inner layers × `3` outer families, `seeds 105900..105908`, with exact corpus shared openings):**
  - Record exact rank of the true outer key (out of `6,724..6,889` keys) under `R2_uniq`, `MI2_uniq`, and `Hcond_uniq`, plus true vs. max-wrong values.
  - A metric **PASSES** for an outer family iff it recovers the true key at **rank #1** on at least one flat-IC homophonic inner layer.
- **Part B (Gated Screen on `data/corpus.json` + `4` matched global-relabeling controls):**
  - Run ONLY the outer families & metrics that pass Part A calibration across `data/corpus.json` and `4` matched global-relabeling controls (`seed = 105950`), reporting top candidates and whether actual beats all 4 controls by a calibrated margin (`>= 50%` of the planted signal gap above noise).
- Independent auditor `check.py` (no imports from `run.py`) independently verifies hashes, unique-transition masks, planted calibration metrics/ranks, and actual top candidates.
- Runtime budget: `< 60` seconds. No retuning after viewing outcomes.
