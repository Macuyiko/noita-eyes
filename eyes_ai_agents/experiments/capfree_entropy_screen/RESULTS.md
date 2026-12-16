# N1051: Cap-Free (K Unrestricted up to 83), Language-Agnostic IC/Entropy Screen Across Four Compact Families

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; zero-based, header-inclusive, half-open intervals; external `raw[0]`, **zero alphabet cap `K <= 83`**, **zero language/letter-order assumption**). Every candidate key is scored by relabeling-invariant Unigram IC (`IC`), Shannon entropy (`H_1`), and Bigram Mutual Information (`MI_2`).

Independent auditor `check.py` (without importing `run.py`) literally decrypts and verifies all six reported top actual candidates (including physical reserve-array replay and `Z_82` bijection-quotient invariance for Family 3, literal forward-state `R3` replay for Family 4, and an independent exhaustive `E1` re-scan of Family 1A) (`AuditSHA256=8b404806c98a7c1c4a7fa9953a9c9d6b89a7ff94b29408b40e0a494d5ea7f1fd`).

## Calibration (`10` Fresh Mixed-Case + Digits + Punctuation `K = 75..83` English & Finnish Positives)
- **All `10/10` pass at rank #1:** Every planted key (1A EN/FI, 1B EN, 1C FI, RC4 EN/FI, Stationary-Spare+Rotation EN/FI at `K = 82`, and Cap-Free `R3` EN/FI at `K = 83`) is recovered at rank #1 with full-corpus **`IC = 0.0638..0.0782`** and **`H_1 = 4.22..4.36 bits`** (vs. uniform noise `0.0120` / `6.32 bits`).

## Exhaustive Cap-Free Results on `data/corpus.json` (`22,224,954` Equivalent Keys)

| Family (Cap-Free, `K` up to `83`) | Equivalent keys | Actual best `IC` | Actual `H_1` (bits) | Distinct | Leads `>= 0.030` | 4-Control max `IC` range |
|---|---:|---:|---:|---:|---:|---|
| **1A:** 1st-order plaintext-autokey `c - a*p_{t-1}` | `6,888` | `0.01327` | `6.258` | `83` | **`0`** | `0.01328..0.01363` |
| **1B:** 1st-order + progressive `c - a*p_{t-1} - b*t` | `13,448` | `0.01382` | `6.232` | `83` | **`0`** | `0.01328..0.01376` |
| **1C:** 2nd-order plaintext-autokey `c - a*p_{t-1} - b*p_{t-2}` | `13,612` | `0.01360` | `6.233` | `83` | **`0`** | `0.01347..0.01375` |
| **2:** 2-element mod-83 RC4 (`(k0, k1) in 0..82`, both signs) | `13,778` | `0.01400` | `6.227` | `83` | **`0`** | `0.01298..0.01303` |
| **3:** Stationary-spare + rotation (all `82` spares × `82` rotations × `40*82` affine reserves, `K <= 82`) | `22,054,720` | `0.01344` | `6.228` | `82` | **`0`** | `0.01352..0.01371` |
| **4:** Cap-free affine-`P_0` `R3` (`SWAP01/REV41/INV83`, `s in {1,29,31,37,41,54}`) | `122,508` | `0.01341` | `6.234` | `83` | **`0`** | `0.01287..0.01356` |

## Conclusions & Scope
- **Zero unigram-concentration leads (`0` keys `>= 0.030`, max `IC = 0.0140` vs. `0.064..0.078` on mixed-case `K = 75..83` English/Finnish plants):** Dropping the `K = 27 / 37` alphabet cap completely confirms that none of these four structured-key families unlocks a natural-language plaintext (in any language, case, or alphabet size `2..83`).
- **Exact scope:** Excludes ONLY natural-language-entropy (`IC >= 0.030`) plaintexts under these four exact structured-key parameterizations. Leaves open:
  1. **Homophonic / pre-flattened inner layers** (where even the true decoded stream `u_t` has flat unigram `IC ≈ 0.012..0.020`, such as `R1` or frequency-balanced 83-homophones, requiring bigram/MI or language-map scoring instead of unigram IC),
  2. **Arbitrary non-affine initial keys (`P_0 in S_83`)** or longer multi-byte/keyword keys (e.g., RC4 with a word password or arbitrary `P_0` in `R3`),
  3. **Non-1-char-per-trigram / compressed / symbolic encodings** whose unigram IC is inherently flat.

## Verification
- Commands:
  - `uv run --no-project python -B experiments/capfree_entropy_screen/run.py`
  - `uv run --no-project python -B experiments/capfree_entropy_screen/check.py`
- `ResultSHA256=1db26d9e13d8d4d89ab24510c03fc77d81a66f1e91956d3785da22d5564f82b7`
- `AuditSHA256=8b404806c98a7c1c4a7fa9953a9c9d6b89a7ff94b29408b40e0a494d5ea7f1fd`
