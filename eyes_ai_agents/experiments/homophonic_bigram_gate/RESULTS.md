# N1059: Bigram-Structure Calibration for Flat-IC Homophonic Inner Layers & Gated Target Screen

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; `917` unique prefix-tree directed body transitions after stripping the `101` exact shared-opening duplicate transitions; zero alphabet-size cap, zero language/letter-order assumption). Independent auditor `check.py` (without importing `run.py`) verifies all hashes, the 917-edge unique prefix-tree mask, literal decryption of all 3 top target candidates, and `Z_82` bijection invariance of `R2_uniq` and `MI2_uniq` (`AuditSHA256=95147af26d24a6314101458aa38a9ea4041aa278a8fca0351872716701a645c7`).

## Part A: Calibration Gate (`9/9` Flat-IC Homophonic Plants Pass at Unique Rank #1)

Even when unigram IC is completely flattened (`IC = 0.0138..0.0160` — invisible to `N1053`'s unigram-IC screen!), **unique prefix-tree repeated directed bigrams (`R2_uniq`)** cleanly recover the exact true outer key at **unique rank #1 (`ties = 1`)** across all 9 planted combinations (`3` homophonic inner layers × `3` outer cipher families):

| Homophonic inner layer | Outer family | True unigram `IC` | True `R2_uniq` | Max wrong `R2_uniq` | True rank (of `~6.8k`) |
|---|---|---:|---:|---:|---:|
| `H_PROP_RAND` (random 83-homophones) | `F1A` (autokey) | `0.0160` | **`226`** | `93` | **`1` (unique)** |
| `H_PROP_RAND` (random 83-homophones) | `F2` (RC4-mod-83) | `0.0149` | **`232`** | `92` | **`1` (unique)** |
| `H_PROP_RAND` (random 83-homophones) | `F3` (spare+rot) | `0.0142` | **`189`** | `177` | **`1` (unique)** |
| `H_PROP_RR` (round-robin 83-homophones) | `F1A` (autokey) | `0.0142` | **`210`** | `91` | **`1` (unique)** |
| `H_PROP_RR` (round-robin 83-homophones) | `F2` (RC4-mod-83) | `0.0138` | **`192`** | `87` | **`1` (unique)** |
| `H_PROP_RR` (round-robin 83-homophones) | `F3` (spare+rot) | `0.0143` | **`225`** | `219` | **`1` (unique)** |
| `H_WPOS_37` (`N1047 R1` `w_pos` 83-homophones) | `F1A` (autokey) | `0.0313` | **`679`** | `132` | **`1` (unique)** |
| `H_WPOS_37` (`N1047 R1` `w_pos` 83-homophones) | `F2` (RC4-mod-83) | `0.0313` | **`652`** | `95` | **`1` (unique)** |
| `H_WPOS_37` (`N1047 R1` `w_pos` 83-homophones) | `F3` (spare+rot) | `0.0377` | **`688`** | `673` | **`1` (unique)** |

*(Note: on `F3`, the runner-up wrong key uses a different initial spare `H'` with the true rotation `s_norm`, which agrees on ~98% of cells; wrong rotations fall around `R2_uniq ≈ 90–106`.)*

## Part B: Gated Target Screen on `data/corpus.json` (`Raw Baseline R2_uniq = 74`)

| Outer family | Equivalent keys | Actual best `R2_uniq` (`key`) | Actual `MI2_uniq` / `Hcond_uniq` | 4-Control max `R2_uniq` | Calibrated homophonic target | Lead? |
|---|---:|---:|---|---|---:|---|
| **`F1A`** (linear plaintext-autokey) | `6,888` | `90` (`a=73, p0=74`) | `2.994 / 3.324` | `[87, 91, 91, 92]` | `192..679` | **No** |
| **`F2`** (2-element mod-83 RC4) | `13,778` (`6,889` streams) | `111` (`k0=80, k1=57`) | `2.949 / 3.324` | `[101, 102, 103, 105]` | `192..652` | **No** (`+6` vs `+100..550` calibrated gap) |
| **`F3`** (stationary-spare + rotation, affine reserves) | `22,054,720` (`6,724` pairs) | `103` (`H=1, s=35`) | `2.974 / 3.317` | `[103, 104, 104, 106]` | `189..688` | **No** |

## Conclusions & Scope
1. **Validated fast flat-IC detector:** `R2_uniq` (repeated directed bigrams on the 917 unique prefix-tree transitions) reliably recovers outer keys at unique rank #1 (`9/9`) even when the inner layer is a completely flat-unigram (`IC = 0.014`) random 83-homophone substitution, with zero language or alphabet-cap assumptions.
2. **Closed the `N1053` flat-IC blind spot for `F1A`, `F2`, `F3`:** None of `F1A` (plaintext-autokey), `F2` (2-element mod-83 RC4), or `F3` (stationary-spare + rotation across all `22.05M` affine reserve orders) yields a homophonic/bigram lead on `data/corpus.json` (`actual R2_uniq = 90 / 111 / 103` vs. `189..688` calibrated range and `87..106` controls).
3. **Reusable tool for future screens:** Any new compact outer cipher family (including keyword-seeded decks or new state rules) can now be screened **simultaneously** for both natural-text (`IC`) and flat-unigram homophonic (`R2_uniq`) inner layers in seconds.

## Verification
- Commands:
  - `uv run --no-project python -B experiments/homophonic_bigram_gate/run.py`
  - `uv run --no-project python -B experiments/homophonic_bigram_gate/check.py`
- `ResultSHA256=ef70d4a5c1072168066842f54ea53abc621790cee1f09e0fa3b7cb1bed1ad722`
- `AuditSHA256=95147af26d24a6314101458aa38a9ea4041aa278a8fca0351872716701a645c7`
