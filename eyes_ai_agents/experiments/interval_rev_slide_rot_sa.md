# N2309 — Calibrated Blind SA Scan of User #16 #4 Local Interval-Reversal & Rotating Card-Slide Ciphers (`H82` & `R83`, `996` Canonical Orbits, `1.397B` Evals)

## Motivation & Exact Model

Closes two completely untested non-swap per-character local-window + global-rotation families directly motivated by User #16 #4 Row 2 (*"Circular rotations + Reverse an interval centred on the selected position"*) and extending `N2297`'s `S = 0`-only Solitaire card-slide scan to **all** non-zero rotations $S$:

1. **`H82_REV_ROT` (`168` canonical orbits):** `w in {3, 4, 5, 6}` $\times$ `S in 0..41` (covers 100% of `S in 0..81` by reflection symmetry):
   `emit D[p]; swap(D[p], D[82]); rev_around(p, w) on D[:82]; rot(D[:82], S)`.
2. **`H82_SLIDE_ROT` (`328` canonical orbits):** `d in {2, 3, 4, 5}` $\times$ `S in 0..81` (covers 100% of $\pm d \times$ all `S` by reflection):
   `emit D[p]; swap(D[p], D[82]); slide(p -> (p+d)%82) on D[:82]; rot(D[:82], S)`.
3. **`R83_ROT_REV` (`168` canonical orbits):** `w in {3, 4, 5, 6}` $\times$ `S in 0..41` (covers 100% of `S in 0..82` by reflection):
   `emit D[p]; rot(D, S); rev_around(p, w)`.
4. **`R83_ROT_SLIDE` (`332` canonical orbits):** `d in {2, 3, 4, 5}` $\times$ `S in 0..82` (covers 100% of $\pm d \times$ all `S` by reflection):
   `emit D[p]; rot(D, S); slide(p -> (p+d)%83)`.

## Corpus, Roundtrip Checks & Calibrated Controls

- **Corpus:** `data/corpus.json` (`sha256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), `raw[1, end)` (`1,027` body cells), strictly the 60 repeat-supported weak ties only, zero language/layout/$K$ cap (`K = 26, 29, 41, 52, 58, 60, 82` all live).
- **Script:** `experiments/interval_rev_slide_rot_sa.py` (`sha256` in `interval_rev_slide_rot_sa.json`).
- **Exact Roundtrip Verification:** Independent pure-Python encryptors vs $O(w)$ circular-phase Numba decoders verified `1,027/1,027` exact match (`bt = 0, ill = 0`) across all 4 families before search.
- **20 Matched Planted & Null Controls (`8 x 150k = 1.2M` evals IC; `12 x 300k = 3.6M` evals MLE `FLAT41`):**
  - `H82_SLIDE_ROT`: `K29_d3 = -78.59`, `K41_d5 = -51.84`, `K58_d4 = -38.64` vs `NULL = -4.03`; `MLE_FLAT41 = 3855.8 (K=47)`.
  - `H82_REV_ROT`: `K29_w4 = -21.88`, `K41_w4 = -17.77`, `K58_w3 = -20.59` vs `NULL = -1.64`; `MLE_FLAT41 = 4024.6 (K=62)` (note: `K29_w6 = -5.90` weakly calibrated -> `w = 6` remains `UNKNOWN`).
  - `R83_ROT_SLIDE`: `K29_d3 = -20.28`, `K41_d5 = -7.03` vs `NULL = +1.58`; `MLE_FLAT41 = 4056.9 (K=62)`.
  - `R83_ROT_REV`: `K29_w4 = -11.17`, `K41_w4 = -10.51` vs `NULL = +2.54`; `MLE_FLAT41 = 4057.1 (K=58)` (note: `K29_w6 = -1.21` weakly calibrated -> `w = 6` remains `UNKNOWN`).

## Results (`996` Orbits + `12` Deep IC & MLE Passes = `1,396,800,000` Target Evals, `815.54s`)

| Family | Orbits | Scan Best `E` | Scan Best `(S, w/d)` | Deep Top-3 Best `IC_E` | Deep Top-3 Best `MLE_E` | Matched `MLE_FLAT41` Ctrl | Genuine Hits |
|---|---:|---:|---|---:|---:|---:|---:|
| `H82_REV_ROT` | 168 | `-14.72` (`bt=27, K=82`) | `(28, 3)` | `-16.55` (`bt=22, K=82`) | `4295.8` (`K=80`) | `4024.6` (`K=62`) | **0** |
| `H82_SLIDE_ROT` | 328 | `-16.26` (`bt=17, K=82`) | `(54, 2)` | `-17.44` (`bt=26, K=82`) | `4280.1` (`K=79`) | `3855.8` (`K=47`) | **0** |
| `R83_ROT_REV` | 168 | `-17.69` (`bt=10, K=83`) | `(1, 3)` | `-21.09` (`bt=4, K=82`) | `4263.4` (`K=78`) | `4057.1` (`K=58`) | **0** |
| `R83_ROT_SLIDE` | 332 | `-14.81` (`bt=4, K=83`) | `(82, 2)` | `-16.55` (`bt=4, K=83`) | `4338.3` (`K=82`) | `4056.9` (`K=62`) | **0** |

## Honest Scope & Limitations

- All `12` deep target passes remained flat `K = 78..83` witnesses (`206` to `424` nats worse than matched `FLAT41` MLE controls; `0` genuine hits). At `w = 3` (`R83_ROT_REV`, which coincides with `swap(p-1, p+1)`) and `d = 2` (`R83_ROT_SLIDE`), `bt = 4` reflects small-support `K = 82..83` overfitting rather than low-entropy plaintext recovery.
- This is a calibrated heuristic SA recovery scan, **not** a formal deductive exclusion. Weakly calibrated `w = 6` (`H82_REV_ROT` and `R83_ROT_REV`), larger windows `w, d >= 7`, binary-triggered variants, and ultra-flat `K > 58` plaintexts remain `UNKNOWN` / open.
