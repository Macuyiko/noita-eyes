# N1538: Noita LuaJIT 2.1 & 9 Modern Engine PRNG `B`s (`[26..57]`) + Physical/Möbius/Keyword Edge-Stride Closer

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27` (`space={0}`, letters `[1..26]`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, `node_cap=200,000`:
  - **Part 1 (`PRNG10_ALL32S` — 10 previously untested engine/modern PRNGs as `B` across ALL `32` zero-repeat strides `[26..57]`, including `s=27=K` and `s=56=-27 mod 83`):**
    - Exact **Noita LuaJIT 2.1** 4-state Tausworthe PRNG (`math.randomseed` / `lj_prng_u64`), `C++11 std::minstd_rand` (`48271`), `PCG32`, `SplitMix64`, `xoshiro256**`, `Mulberry32`, `glibc rand()` (type-3 additive lagged Fibonacci), `Java java.util.Random` (48-bit LCG), `xorshift32`, `xorshift64*`.
    - Seeded across integers `0..200`, `20` iconic constants/dates, and top `50` Noita/Finnish/Hermetic keywords hashed via `FNV1a-32` & `DJB2` -> `3,297` unique non-cyclic `B` x `32` strides = **`105,504` rules**.
  - **Part 2 (`PHYS_MOB_KW_EDGE6` — closing the `s in {26, 27, 28, 55, 56, 57}` edge-stride gap):**
    - `2,874` unique physical/grid/rail-fence/imperfect-riffle/$\mathbb{F}_{83}$-power/Möbius & non-PRNG keyword (`RC4-KSA 1x/3x`, `SwapChain`, `KeyedCol`, `SHA256/MD5/FNV-Sort`) `B` permutations x `6` edge strides = **`17,244` rules**.
- **Total:** `122,748` completely 0%-tested arbitrary-$P_0$ 2-Class rules (`407.1s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB LUAJIT21 s=42 R27`: **`status=1`** (PASS)
- `CALIB XOSHIRO s=1337 R56`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `PRNG10_ALL32S` (`3,297` engine PRNG `B` x `32s`) | 105,504 | 105,504 (100.00%) | 0 | 0 | 373.8s |
| `PHYS_MOB_KW_EDGE6` (`2,874` phys/Möb/KW `B` x `6s`) | 17,244 | 17,244 (100.00%) | 0 | 0 | 33.2s |
| **Total (`N1538`)** | **122,748** | **122,748 (100.0000%)** | **0** | **0** | **407.1s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `122,748` tested arbitrary-$P_0$ rules (also implies `327,291` pairs for `PRNG10` via `N1338`).
- `OMIT_PREV`, double-space, `K != 27`, strides outside `[26..57]`, unseeded/arbitrary `B`, and PRNG seeds outside the tested set remain outside scope.
