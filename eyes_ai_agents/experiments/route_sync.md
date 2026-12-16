# N2211. A header choosing only the first permutation cannot repair the shared-start model

## Scope

All nine panels from raw 0 to end, zero-based header-inclusive. All exposed. Common arbitrary 83-card permutation, fixed readable subset H, read then update. Every emitted card must land outside H. The two fixed updates differ by one transposition. The header is itself a read and may choose either update freely. Thereafter the switch is any common deterministic function of the body input history including the current input. It can also use the observed body ciphertext history and time. The header leaves no independent state in that function. No language, alphabet size or alignment hypotheses. This is a feasibility exclusion, not a held-out test.

## Why the reduction works

N2208 reduces to an optional exchange at slots 0 and d before left rotation by one, and eliminates all d except 2..9 even with independent decisions. N2210 route_branch eliminated 8 and 9 under the body rule. All headers making the same choice would give one common body start, excluded by N2209. Therefore both choices must occur.

N2210 shows that 66 then 5 are respectively read at the same slots across all panels. Hence both corresponding body decisions agree everywhere. Neither label can start in slots 0 or d. The two header choices send these slots to 82 and d-1 in opposite orders, and common further permutations keep them distinct. The controls and explicit path enumeration check these deductions.

For two identical body ciphertext prefixes, equal header decisions force equal switches throughout the prefix. Opposite header choices effectively exchange the names of two initial cards. Until either is seen, both the input histories and body ciphertext histories are identical and every decision agrees. This holds inductively since applying the same permutation preserves the name exchange. These are necessary clauses only. No equality is required after the first observed difference or affected name. An update that inspects the full deck, carries a header flag, sees private state or future inputs, or has external randomness need not satisfy this condition.

## Coverage

N2210 route_free supplied the remaining 35 readability combinations at positions 0,d,82,d-1 across d=2..7, including every timeout. route_sync closed 29 at 140000 conflicts per case. route_retry split the six unresolved cases at slots 79 and 80. The three possibilities are neither, first only or second only. Both cannot be readable since 80 always moves to 79. Twelve of 18 closed at the same cap. route_depth split six remaining cases at 54,55,56. Again adjacent readable slots are forbidden along this segment, leaving five possibilities for each case. All 30 UNSAT at 300000 conflicts each, maximum 241638. No remaining timeout in this scope.

route_shape and route_depth_controls made 83 pinned examples matching these 83 tested masks, using both header choices and the literal opening 66,5. They all replayed with consistent input-history decisions. These check encoding, not blind recovery. route_cover checks result hashes, first moves, branch coverage and controls. The solver is CaDiCaL via PySAT. No separately checked proof logs. The earlier unconstrained header-memory model remains open.

Use uv run --no-project --with python-sat python -B experiments/NAME.py for route_sync, route_retry, route_shape, route_depth, route_depth_controls and route_cover. Requires earlier N2208?2210 results. Hashes and generated keys are in the adjacent JSON files.
