# N1510 — `!isalpha(ch)` Multi-Slot Punctuation/Space Trigger, ASCII Uppercase, & Case-52 2-Class XGAK (20,640 Arbitrary-P_0 Rules)

## Summary
Tested 2-Class XGAK with multi-slot non-letter triggers (`if isalpha(ch): P <- P o R^s; else: P <- P o B;`, `no_adj = False` with up to `2` consecutive triggers to allow `". "`, `", "`, `": "`, `"  "`, arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + W1[63:93)`, `max_wlen = 12`, `cap = 150,000`, `43` catalog `B × 30` strides `s in [27..56]`) across `16` layouts (`20,640` rules) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
- `TRIG_BEFORE` (`TRIG=[0..m-1], ORD=[m..m+25]`) & `TRIG_AFTER` (`ORD=[0..25], TRIG=[26..26+m-1]`) for `m in {2, 3, 4, 5, 6, 8}`.
- `ASCII_PUNCT6` (`ORD=[33..58]`, `TRIG={space , - . : ?}` in `ch-32`) & `ASCII_PUNCT10` (`+ ! " ' ;`).
- `CASE52_SP1` (`ORD=[1..52]`, `TRIG={0}`) & `CASE52_PUNCT4` (`ORD=[4..55]`, `TRIG=[0..3]`).

## Mandatory Planted Calibrations (Arbitrary `P_0`, With Adjacent `". "` Triggers)
- `TRIG_BEFORE_m6 (s=35, MONGEAN_0)`: **`status = 1`** (`23.82s` incl. JIT).
- `TRIG_AFTER_m6 (s=31, MILK_FWD)`: **`status = 1`** (`0.01s`).
- `ASCII_PUNCT6 (s=31, MILK_FWD)`: **`status = 1`** (`0.65s`).

## Results (`1,290` Rules Per Layout)
| Layout | `NO` (Exact) | `SAT` | `CAP` (`150k`) | Runtime |
| --- | ---: | ---: | ---: | ---: |
| `TRIG_BEFORE_m02` | **`1,286` (`99.69%`)** | `0` | `4` | `41.8s` |
| `TRIG_AFTER_m02` | **`1,272` (`98.60%`)** | `0` | `18` | `16.3s` |
| `TRIG_BEFORE_m03` / `TRIG_AFTER_m03` | `613` / `508` | `0` | `677` / `782` | `61.7s` |
| `TRIG_BEFORE_m04` / `TRIG_AFTER_m04` | `291` / `258` | `0` | `999` / `1,032` | `79.2s` |
| `TRIG_BEFORE_m05` / `TRIG_AFTER_m05` | `211` / `216` | `0` | `1,079` / `1,074` | `57.0s` |
| `TRIG_BEFORE_m06` / `TRIG_AFTER_m06` | `185` / `190` | `0` | `1,105` / `1,100` | `51.3s` |
| `TRIG_BEFORE_m08` / `TRIG_AFTER_m08` | `184` / `180` | `0` | `1,106` / `1,110` | `68.5s` |
| `ASCII_PUNCT6` / `ASCII_PUNCT10` | `130` / `98` | `0` | `1,160` / `1,192` | `73.4s` |
| `CASE52_SP1` / `CASE52_PUNCT4` | `9` / `0` | `0` | `1,281` / `1,290` | `83.4s` |
| **Total (`N1510`)** | **`5,631 / 20,640` (`27.28%`)** | **`0`** | **`15,009`** | **`532.5s`** |

## Exact Scope & Conclusion
- At `|TRIG| = 2` (`m = 2`, e.g., `{space, period}`), **`2,558 / 2,580` (`99.15%`) are strictly refuted (`NO`)** and `0` return `SAT`.
- Across all `16` layouts (`20,640` rules), **`5,631` are strictly refuted (`NO`)** and **`0` return `SAT`**; the `15,009` `CAP` rules (`m >= 3`, `ASCII_PUNCT`, `CASE52`, where wider masks exceed `150k` nodes) remain `UNKNOWN`, not excluded.
- Script: `scratch/r3_nonalpha_punct_trigger.py`.
