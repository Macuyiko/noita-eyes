# All irregular forty-position charts and a fixed-shape comparison

The full unknown-shape run returned UNKNOWN. The four-worker fixed-shape run returned UNSAT. Its independent full-formula proof status is verified. The second-head partition separately certified 0/40 heads. Across the prior and current evidence, 9686 of the original 9880 chart/second-head pairs remain over 246 shapes.

All 1036 previously exposed cells appear in each Eyes formula. Coordinates start at zero, include the first symbol, and use half-open ranges. Each panel starts from one arbitrary common permutation; the first symbol is encrypted with the ordinary rule. D=33 and S=8 right. All forty read positions are chosen together for the nine panels. No plaintext isomorph, word, language, or opening cancellation was assumed. There is no held-out evaluation.

## What the two encodings change

With the second head normalized to zero, a reduced ordered binary decision diagram recognises all 9880 valid masks, or 40 masks in the focused run. The BDD has 378 and 482 nonterminal nodes respectively. Every permitted mask was evaluated. Independent model counting verifies there are no extra accepts, and full truth tables validate every node encoding. Across nine distinct ordinary headers, at most one initial swap can passively touch card 5. At least eight therefore follow its default path into raw2. The solver shares its initial slot and the resulting read-mask membership; each individual panel branches correctly if its header touches that card. Literal enumeration checks the raw2 destination rules.

For the consecutive-gap shape, a change of deck coordinates fixes its 40 slots at 0..37, 40 and 80 and shares an unknown second head across panels. Its 40 equality indicators select the initial position of 66. This reduces the formula from 4053982 to 2523961 clauses. A required use of each physical run is justified for the Eyes by N1016; the known control independently uses all 40 positions. check_direct.py reconstructs the exact CNF hash from a literal swap table. All positive source clauses were also evaluated under the known physical key before search. The first direct launcher selected a previous helper from the Python module path and immediately failed to open the inputs; it was corrected before either direct search began.

| Input | Native status | Solver seconds | Total worker conflicts |
|---|---:|---:|---:|
| broad_control | UNKNOWN | 240.35 | 1198378 |
| broad_actual | UNKNOWN | 240.33 | 1378663 |
| focused_control | UNKNOWN | 240.59 | 1322966 |
| focused_actual | UNKNOWN | 240.41 | 1332572 |
| direct_control | SAT | 224.36 | 4019308 |
| direct_actual | UNSAT | 197.22 | 3494878 |

All controls use the same full-length planted rows, with a noncancelling opening. The root and heads are translated only for the fixed-coordinate run. Each native solve uses the same four-worker Kissat portfolio and 240-second cap. The direct planted model was independently decoded and replayed on all 1036 cells. The entire root and all inputs match the planted values. The earlier normalized planted timeouts remain unresolved. The SAT search does not attempt to select a language.

Independent certificate budgets were 600 seconds for the full native-negative case and 220 seconds per group for a disjoint eight-way cover of its common second input. Each checked artifact passed lrat-trim twice; timeout branches contribute no negative evidence. The applicable initial disjunction and each appended clause, formula and retained proof hash were checked. Inputs, solver outcomes, hashes and exact scope appear in result.json and cover/result.json.

## Smaller alphabets and the exact containment limit

Every maximal irregular forty-position set has three runs of consecutive physical positions. Each pair of entire runs fits in a 41-position window. Conversely, a 41-position window cannot meet all three runs. All 247 certificates are in geometry.json. Hence every surviving model using such a chart must use positions from all three runs. Under the focused chart this forces at least one use of each singleton 40 and 80.

For any nonempty universally no-double set of k heads, list the cyclic gaps between them in the order obtained by stepping 41 slots at a time. Each gap g is at least two. Fixing its endpoints, at most floor(g/2)-1 additional heads fit between them, and that bound can be attained independently in every gap. The largest legal containing set therefore has size (83-o)/2, where o is the number of odd gaps. This applies to arbitrary sparse charts and gives a necessary and sufficient geometric containment test. The starts of the odd gaps themselves form an o-position certificate with exactly the same maximum extension size. Fewer than o marked positions cannot certify that bound.

To count absolute k-position charts with a specified o, mark a first head and choose which o of the k gaps are odd. Distribute the remaining (83-2k-o)/2 pairs of spare slots among the k gaps. Multiply by 83/k to remove the marking. These geometric counts assume no distribution on plausible author choices or plaintext. Maximum-extension sizes and counts were independently verified against exhaustive subset/superset enumeration on all 2194 nonempty independent sets of odd cycles of lengths 5 through 15.

| Largest containing chart | Legal 37-position sets |
|---|---:|
| 41 | 7,585,370 |
| 40 | 159,292,770 |
| 39 | 687,409,569 |
| 38 | 854,524,176 |
| 37 | 279,067,580 |

Of 1987879465 legal 37-position sets, 7585370 fit a 41-position chart and 159292770 more fit a 40-position chart. A complete width-40 exclusion would reach 8.3948% by containment, including the 0.3816% previously excluded by width 41. This is a count of chart geometries and excludes no unseen cipher by statistical inference.

The now-excluded focused shape and its rotations cover another 700188 size-37 sets outside width 41, by containment. Each must include both singleton positions and 35 of the 38-position run. Intersections of distinct rotated charts contain at most three positions unless they fit width 41; hence none of these size-37 sets is double-counted. coverage.json records the rotation check.
