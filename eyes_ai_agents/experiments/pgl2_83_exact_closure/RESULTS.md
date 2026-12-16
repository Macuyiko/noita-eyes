# N1233 — H2-Free Exhaustive PGL(2, 83) + Arbitrary S-Box Closure & Prime-Degree Transitive Group Deduction

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Model & Scope
Tests whether the six clean shifted symbol-to-symbol isomorphs (excluding the false overextension `H2` before pos 68) can be realized by any left-equivariant relative-map group inside `PGL(2, 83)` acting on `P^1(F_83)` (`84` points) under an arbitrary unknown output S-box `S: {0..82} -> P^1(F_83)` (`83!` choices).

Clean isomorph intervals used:
- `H3`: `E4[68:102) ~ W4[71:105)` (`L=34`, shift `+3`)
- `M_late`: `W4[68:101) ~ E5[66:99)` (`L=33`, shift `-2`)
- `M_early`: `W4[34:67) ~ E5[33:66)` (`L=33`, shift `-1`)
- `H5`: `W1[29:57) ~ E2[34:62)` (`L=28`, shift `+5`)
- `W1S`: `W1[33:66) ~ W1[63:96)` (`L=33`, shift `+30`)
- `H1`: `E2[39:71) ~ E2[74:106)` (`L=32`, shift `+35`)

## Calibration & Exact Result
- **Planted calibration:** Synthetic `PGL(2, 83)` witness (`ell_4` order >= 10, random `S_83` relabeling) recovered `100%` exactly on all 6 maps.
- **Exhaustive search:** Enumerated all `165 x 77 = 12,705` oriented conjugacy class pairs `(g, h)` in `PGL(2, 83)` for `(H3, M_late)` in `0.005s`.
  - Joint `(H3, M_late)` leaves a single unique solution up to sign (`ell_4 / ell_79`) on 38 symbols.
  - Testing that unique solution against the remaining 4 clean maps fails every single one (`M_early`: `3/4`, `H5`: `3/5`, `W1S`: `3/5`, `H1`: `3/5`).
- **Outcome:** `0` survivors across all `12,705` conjugacy classes and all `83!` arbitrary S-boxes.

## Group-Theoretic Deduction (Model-Conditional)
Because `83` is prime and the 6 clean maps connect `80/83` symbols into one component:
1. Cyclic / abelian `C_83` is excluded by `0/17` commuting squares across the clean maps.
2. `AGL(1, 83)` and its subgroups are excluded by `N791`.
3. `PGL(2, 83)` on `P^1(F_83)` is excluded above without using `H2`.
4. By Burnside's theorem and the classification of finite simple groups, no other proper transitive subgroup of prime degree 83 exists (`83` is not `(q^d-1)/(q-1)` for `d >= 3` and not `11` or `23`).

Therefore, any exact left-equivariant relative-map group realizing these 6 clean isomorphs must be `A_83` or `S_83`.

## Revisit Condition
Revisit only if one or more of the 6 clean isomorph intervals (`H3`, `M_late`, `M_early`, `H5`, `W1S`, `H1`) is shown to be an inexact/non-functional coincidence or if the relative maps do not act transitively on the 83 output symbols.
