# N2210. What the headers cannot change in the guarded two-shuffle model

All nine raw panels, zero based, header at 0. No new or blind data. N2208 assumptions: same arbitrary initial deck, fixed readable positions H, emit one card then apply either permutation, every actual emitted card lands outside H. The two permutations differ by exactly one swap. No ties, alphabet cap or order assumption on labels. N2208 reduces to left one with optional prior swap at 0,d and excludes all except d=2..9 in both frames.

## Forced input agreement with the header processed

Allow a different decision at every cell in every panel. Raw 1 is 66 everywhere and raw 2 is 5 everywhere. If a card has moved to two different slots by t=1 or 2, its initial slot must be q or d+q for 0<=q<t. It first encounters the swap at tick q. Because d>=2, the possible final slots are 83-t+q and d-t+q. For a difference, both must be readable and both decisions must occur at q. route_open checks these paths by explicit deck evolution.

route_front rules out those necessary conditions for all 24 cases with full physical replay. route_verify independently requires the target slots not be unanimous by forbidding every column of nine read indicators being simultaneously true. Separate executions are guaranteed by nine distinct headers. No initial rank cuts. 14 of 16 UNSAT directly, two UNKNOWN. For raw 2, d=7,9 route_final splits at starting slot of 5 being 0,1,d,d+1 or any other position. All ten UNSAT. Each search capped at 140000 conflicts. All 24 original, 16 alternative and two retry pinned generated controls with varying inputs passed. Controls test encoding only.

Thus **if a fit exists**, the first two body inputs are identical across all panels, respectively. The two inputs need not be distinct from each other. Only cross-panel agreement is claimed.

## Other checks

route_free divides the fully independent choices by readability of positions 0,d,82,d-1. Both destinations readable forbids either source readable in a minimal H (discard unused slots). For d=2 slot 1 always goes to 0 so both cannot be readable. With 70000 conflicts per case, 119 of 204 UNSAT, 85 UNKNOWN, 16 positive pins passed. Neither frame is fully excluded at any of the eight distances. All empty masks fail, so some source or destination must actually be read.

route_branch tests a header that changes only the deck. Future choices are functions of body input history, including current input, with no separate retained header flag. Same header choice and identical body prefix force identical updates. Opposite choices initially exchange the names of two cards. Until either is encountered, identical body ciphertext requires the same inputs and therefore the same updates. These necessary clauses reject d=8,9. The rest hit 180000 conflicts. Eight pinned generated histories passed. This does not exclude retaining a header flag. Solver UNSAT outcomes lack separate proof logs.

Run uv run --no-project --with python-sat python -B experiments/NAME.py for route_free, route_branch, route_front, route_verify, route_final and route_open, using N2208 route_scan.json. JSON files store hashes and results.

