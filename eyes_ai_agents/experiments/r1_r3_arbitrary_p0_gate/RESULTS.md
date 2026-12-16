# N1060: Arbitrary-P0 (S_83) Local-Basin & Blind R2_uniq Recovery Capability Gate for R1 and Cap-Free R3

Strict synthetic capability & landscape gate on `4` fresh planted unknown-`P_0` corpora (`2` `R1_HOMO83` + `2` `R3_CAPFREE`, `seeds 106000..106003`, training panels `E1..E4` = `713` unique transitions, held-out `W4, E5` = `204` unique transitions). **ZERO actual-corpus fitting performed.**

Independent auditor `check.py` (without importing `run.py`) re-implements literal forward-state `P_t` decoders for `R1` and `R3`, verifies 100% roundtrip decryption of all 4 planted corpora, and independently verifies true vs. selected training/held-out `R2_uniq` and held-out symbol accuracies (`AuditSHA256=185ad5757b81179d5b2f5ad7677a625532dc4ad239141c2474fb87dad9e86a64`).

## Outcome: CAPABILITY GATE FAILED (`0/2` `R1_HOMO83`, `0/2` `R3_CAPFREE`) — Zero Actual Fits

| Plant | `d=0` (true) | `d=1` med (`>true`) | `d=2` med | `d=4` med | `d=8` med | `d=16` med | `d=32` med | `random` med | SA best train `R2` | Held-out `R2` (true) | Held-out acc | Exact `P_0` slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R1_106000` | **`482`** | `344` (`0/200`) | `245` | `115` | `63` | `49` | `42` | `41` | `111` | `2` (`74`) | `1.3%` | `1 / 83` |
| `R1_106001` | **`485`** | `326` (`0/200`) | `238` | `122` | `58` | `44` | `44` | `41` | `111` | `4` (`67`) | `1.3%` | `0 / 83` |
| `R3_106002` | **`554`** | `404` (`0/200`) | `296` | `167` | `86` | `56` | `47` | `44` | `127` | `3` (`84`) | `2.6%` | `0 / 83` |
| `R3_106003` | **`565`** | `431` (`0/200`) | `325` | `145` | `101` | `67` | `52` | `53` | `134` | `2` (`88`) | `1.3%` | `2 / 83` |

## Landscape Diagnosis
1. **Sharp local peak, flat global avalanche plateau:** `R2_uniq` cleanly peaks at true `P_0` (`0/800` 1-swap neighbors exceed truth across all 4 plants) and retains a visible gradient through `d <= 8` swaps — **but completely flattens into the random noise floor by `d = 16..32` swaps** (`median 42..52` vs. random `41..53`).
2. **Why blind single-swap SA fails (`1.3–2.6%` held-out accuracy ≈ random `1/83`):** Starting from a uniform random `P_0` (distance `~78` swaps from truth), wrong triggers early in each panel avalanche `P_t` into uncorrelated states; SA climbs training-noise fluctuations up to `R2_uniq = 111..134` (`0..2` exact `P_0` slots) without ever approaching the `d <= 8` basin.
3. **Consequence:** Do **not** run blind single-swap `S_83` annealing on `data/corpus.json` for `R1` or `R3` (nor add extra restarts/seeds to rescue this flat landscape). Reaching an arbitrary `P_0` in a trigger-updating cipher requires either a **key-generation prior** (e.g., keyword/passphrase/PRNG-seeded `P_0`) or **prefix-by-prefix / exact structural recovery** that avoids early-trigger avalanche.
4. **No cipher exclusion:** This failed capability gate leaves arbitrary-`P_0` `R1` and cap-free `R3` `UNKNOWN`, not excluded.

## Verification
- Commands:
  - `uv run --no-project python -B experiments/r1_r3_arbitrary_p0_gate/run.py`
  - `uv run --no-project python -B experiments/r1_r3_arbitrary_p0_gate/check.py`
- `ResultSHA256=412de222ce7a479324bff144b5b99fed8aaefad1579b45bcb8f9b3fbc6a11ac3`
- `AuditSHA256=185ad5757b81179d5b2f5ad7677a625532dc4ad239141c2474fb87dad9e86a64`
