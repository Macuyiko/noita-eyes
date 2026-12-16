# N2298 — Exact Weak-Policy & Non-Common-Reset Algebraic Exclusions for Two-Wheel / Three-Wheel Coupled-Rotor Schedules & Independent Per-Panel IV Ciphers ($\mathbb{F}_{83}$ & Peeled $\mathbb{Z}_{82}$)

## 1. Objective & Scope

This experiment extends our exact algebraic exclusions (`N2287`, `N2288`) in two orthogonal directions:
1. **Multi-Wheel / Coupled-Rotor Additive Schedules:** Lorenz/Vernam-style coprime-period two-wheel (`key1[i % P1] + key2[i % P2]`), three-wheel (`key1[i % P1] + key2[i % P2] + key3[i % P3]`), and periodic rotor + linear wheel drift (`key[i % P] + S * i`), reaching combined periods up to **`1,001`** (`7 * 11 * 13`).
2. **Non-Common-Reset (Independent Per-Panel Starting Offsets / IVs `off[0..8]`):** Adds 9 independent free variables `off[m]` (one arbitrary per-panel starting key shift for each of the 9 panels `E1..W4`) so panels do NOT need to share a common Layer-1 starting shift!

- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells; `1,018` peeled `82+1` tokens `raw[2, end)`), strictly the **60 repeat-supported weak ties** only, **NO alphabet cap** (valid for ANY $K \le 83/82$), NO language/class/layout assumptions.
- **Script:** [twowheel_nonreset_exact.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/twowheel_nonreset_exact.py) (SHA-256 `950435acece9a41d7ab35077d980941bb7ca019ef987f5e03c36690a5e570c8d`), `9.38s` runtime.
- **Planted Controls:** **12/12 PASS (`0` false exclusions)** across all four theorems on both Raw-83 and Peeled `82+1` (including per-panel IVs, 2-wheel, 3-wheel, and periodic+drift).
- **100% Dual-Certificate Verification:** All **566 / 566** exclusions (`0` failures) were independently verified by explicit dual vectors multiplied directly against the raw tie matrix ($\mathbb{F}_{83}$ collision certs for Raw-83; $\mathbb{F}_{41}$ `FIB3` or $\mathbb{F}_{41} \times \mathbb{F}_2$ `CRT_PARITY` certs for Peeled `82+1`).

## 2. Exact Theorems (566 / 566 Dual-Cert Verified, 0 Failures)

| Theorem | Model (ANY secret $X \in S_{83}$ / $S_{82}$, ANY $K \le 83/82$) | Space Tested | Excluded | Exact Scope |
|---|---|---:|---:|---|
| **Thm 1a** | Non-common-reset Raw-83 periodic Vigenère + per-panel IV `off[0..8]` | `P = 1..100` | **28 / 100** | All consecutive **$P = 1..24$** plus $\{26, 28, 30, 35\}$. |
| **Thm 1b** | Non-common-reset Peeled-82 periodic Vigenère + per-panel IV `off[0..8]` | `P = 1..100` | **18 / 100** | All consecutive **$P = 1..13$** plus $\{15, 16, 22, 30, 35\}$. |
| **Thm 1c** | Non-common-reset Peeled-82 polynomial-drift + per-panel IV `off[0..8]` | `D = 1..24` | **14 / 24** | **100% excluded for EVERY degree $D = 1..14$** even with 9 completely independent per-panel starting shifts! |
| **Thm 2** | Two-wheel coprime-period rotors `key1[i%P1] + key2[i%P2]` (`2 <= P1 < P2 <= 30`, $\gcd=1$) | `248` coprime pairs | **108/248** Raw-83 (`max P1*P2 = 221`); **94/248** Raw-83+IV (`max = 208`); **37/248** Peeled-82 (`max = 100`); **28/248** Peeled-82+IV | Excludes over 60% of small/medium coprime two-wheel schedules on Raw-83 and >53% even with independent per-panel IVs. |
| **Thm 3** | Three-wheel pairwise-coprime Lorenz-style rotors `key1[i%P1] + key2[i%P2] + key3[i%P3]` (`2 <= P1 < P2 < P3 <= 17`) | `183` triples | **107/183** Raw-83 (`max P1*P2*P3 = 1,001`); **88/183** Raw-83+IV (`max = 990`) | Excludes three-wheel additive schedules up to combined period **1,001** (`7 * 11 * 13`). |
| **Thm 4** | Periodic rotor + linear wheel drift `key[i%P] + S*i` (`P = 2..50`) | `49` periods | **24/49** Raw-83 (`2..24, 26`); **10/49** Peeled-82 (`2,3,4,7,8,9,11,13,16,22`); **10/49** Peeled-82+IV (same 10!) | Note: Raw-83 + per-panel IV + linear drift has `0/49` exclusions (linear drift + 9 IVs frees the weak-tie graph mod 83, whereas mod 41/CRT on Peeled-82 still excludes all 10 periods!). |

## 3. Boundaries & Open Scope

- Peeled `82+1` theorems assume common Layer-2 (`outer_deck`) `raw 1` reset while allowing completely independent Layer-1 per-panel starting offsets `off[0..8]`; Raw-83 `+IV` theorems require NO common starting key offset at all (still assuming a shared cipher alphabet `X`).
- Surviving wheel combinations (`P1 + P2` large enough to absorb the 60 weak ties), non-abelian / Enigma-style composed rotors `R2(R1(p + r1) + r2)` with non-linear inner wiring `R1`, and irregular-stepping / plaintext-driven rotors remain compatible with the 60 weak ties alone.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 python -B experiments/twowheel_nonreset_exact.py`. Full hashes and excluded lists in [twowheel_nonreset_exact.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/twowheel_nonreset_exact.json).
