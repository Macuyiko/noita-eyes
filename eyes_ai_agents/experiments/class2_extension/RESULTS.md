# N77 — noncommuting class-two extension test and nilpotent corollary

**The puzzle remains unsolved.** No mechanism, historical key, language or
meaningful plaintext was recovered. This record tests three fixed raw window
maps under explicit group-action hypotheses; it does not establish that the
historical cipher implies those maps.

## Frozen experiment

The same registered relations are used without new window selection:

```text
generator 0: E2[39:71] -> E2[74:106]
generator 1: E4[57:90] -> E5[58:91]
generator 2: E4[68:102] -> W4[71:105]
```

Coordinates are zero-based, header-inclusive, half-open. All 1,036 canonical
cells are loaded from `data/corpus.json`; 65 source pairs form the prefix
primary analysis, and all 99 form the full-window diagnostic. The corpus and
earlier results were already exposed. There is no untouched historical holdout,
masked plaintext forecast or discovery significance claim.

The frozen model allows three noncommuting permutations, arbitrary hidden
states, multiple orbits and nonnormal stabilizers, but requires the generated
group to have class at most two and exponent five. The free three-generator
group in that variety has 15,625 elements. Exact subgroup closure, not a fitted
numeric labeling or a search over seeds, tests necessity AND sufficiency for
an abstract finite action. `THEOREM.md` gives the proof. Five was frozen from
the glyph radix; no other exponent, class, window or cipher variant was tested.
There is no authenticated construction clue privileging this model.

For each component, root-path words assign group elements q_v. Source loops
generate a subgroup H of the root stabilizer. Distinct labels u,v are forced
equal if q_u*q_v^-1 belongs to H. If there were no such collisions, the right
action on left cosets H\G would construct an extension. Stabilizers are NOT
replaced by normal closures, and different components are NOT merged.

| Quantity | Prefix primary | Full diagnostic |
|---|---:|---:|
| Source pairs | 65 | 99 |
| Observed graph components | 30 | 15 |
| Largest component labels | 47 | 68 |
| Its generated stabilizer subgroup order | 15,625 | 15,625 |
| Its resulting orbit size | 1 | 1 |
| Forced unordered label collisions | 1,081 | 2,278 |
| First deterministic certificate | 3=4 | 0=3 |
| Signed source-loop factors in certificate | 7 | 4 |
| Expanded generator-word length | 50 | 46 |

Both analyses are exactly **EXCLUDED within the stated map/action scope**.
The collision counts are dependent consequences, not independent supports.
There are zero UNKNOWN/timeouts. The saved certificates contain actual source
edge indices, root paths, loop words and membership products. Certificate
SHA256 values (canonical JSON) are respectively
`6c15300b1168dfd649dcc29067ab692ac211b7d7685bb0d17c3c6d88023ecddf`
and `8a62be029d4b6238537cf5ba0c6ff130638d57d1715f6da5b13b53bf691abf08`.

## Calibration, controls and audit

All frozen preflight gates pass before target analysis:

- 512 associativity/inverse and 128 exponent/centrality arithmetic checks.
- 16 fresh regular-action supplied-coordinate plants, each with 100 observed
  states, and 16 nonregular/noncommuting 25-state supplied-action plants. Both
  full and per-generator two-thirds-prefix graphs survive. This checks exact
  structural compatibility and the nonnormal-stabilizer boundary. It is NOT
  blind key recovery or a held-out plaintext forecast.
- 16 incompatible single-generator cycles of lengths 2/3/4/6 and one full
  125-state class-three unitriangular-action fixture are correctly rejected.
- All 16 global raw-label permutations, applied to the complete corpus, give
  the same collisions up to conjugacy under exactly the same analysis budget.
  They preserve repeats, copies, overlaps and raw window maps. These are
  invariance checks, NOT statistical alternatives or independent confirmations.

The separate checker imports neither engine nor producer. It uses symmetric
group coordinates, left-multiplication subgroup closure and DFS rather than
the producer's triangular coordinates, right closure and BFS. It verifies all
115 saved analyses, every supplied positive key/source edge, collision sets,
subgroup indices, source-grounded certificates, full control transformations,
and input/code hashes. Four damaged-artifact checks reject a missing corpus
cell, a repeated certificate label, a wrong target group value and an invalid
source-loop edge. This is separate same-agent code, not independent human
review. The checker does not claim exhaustive independent replay of the
producer's 640 random arithmetic assertions.

Producer preflight plus all actual/control analyses take 8.268778 seconds.
No failed invocation, post-evaluation refit, language/key optimizer, native
solver, HTTP, old executable dependency, commit or push occurs. Writers
refuse overwriting completed results. The original index's audit-pending text
is preserved; `results/audit.json` records the completed audit separately.

## Post-run dependency review and broader mathematical deduction

**N77 is not independent evidence beyond the existing loop constraints.**
After the frozen run and audit, reviewing the algebra showed why its target
outcome follows from N76. The prefix loop-exponent lattice has index four in
Z^3. For a finite odd-order nilpotent group, the loop subgroup therefore maps
onto the entire abelianization and must be the whole generated group. Its
root orbit is consequently a singleton. This already entails N77's result.

For the FULL windows, the 68-label component's loop vectors span all of Z^3.
In ANY group of finite nilpotency class, a subgroup surjecting onto the
abelianization generates the whole group. Thus the full maps have **no
nilpotent generated permutation-action extension of any finite class**, even
with arbitrary unseen states, exponent, orbit sizes or stabilizers. This is
a post-run mathematical corollary, not a revised preregistered search outcome.
It requires the same three constant-map premises throughout.

`NILPOTENT_COROLLARY.md` supplies the lower-central-series proof and exact
scope. `corollary.py` independently rebuilds integer paths from the canonical
source edges and uses gcds of 3x3 minors to verify the full index one and
prefix index four. Its separate result retains all paths, source edges and
loop vectors. No frozen N77 file or original result is changed by this
supplement. N76's original outcome remains unchanged.

This does not exclude nilpotent ciphers that do not imply these three maps,
establish identical plaintext/selector words, identify a nonnilpotent cipher,
or produce a decoder. No conclusion about arbitrary even-order groups follows
from the PREFIX corollary. No general cipher/language exclusion is claimed.

## Bindings and reproduction

The sole analysis corpus SHA256 is
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`;
relations SHA256 is
`909219b9a5f17edf28a90893c2661e98bb680c43492b3b4dccebf5e33a86ae1f`.
Exact protocol/theorem/engine/producer/checker hashes appear in the index.
All supplied synthetic keys have exact canonical-JSON hashes. No historical
key exists to hash. No fitted model/key description cost or plaintext score
is claimed; there are no learned target parameters, cribs or exceptions.

| Artifact | SHA256 |
|---|---|
| `results/index.json` | `5cbb47a05e0fd40202d5e94ace16af32cdf8b042b4b3e322e22e6253bbaa7112` |
| `results/details.json.gz` (157,325 bytes) | `83a662f9fb005fe97f9b4c5322eea357c4b8b192025e48027d87fb4690e12ec7` |
| `results/audit.json` | `9b36f25bc1f780d44eb8297e4604ad797c30aaba7e374bff1bd381ceccaaa591` |

```text
uv run --no-project python -B experiments/class2_extension/run.py
uv run --no-project python -B experiments/class2_extension/check.py
uv run --no-project python -B experiments/class2_extension/summarize.py
uv run --no-project python -B experiments/class2_extension/corollary.py
uv run --no-project python -B verify.py
```

Result writers are single-use; inspect existing artifacts or run a fresh copy
to reproduce rather than overwrite the original evidence. The read-only
summarizer and baseline verifier can be rerun directly. The full solving goal
remains active and unfinished: actual mechanism/key, meaningful complete
nine-panel plaintext, and distinguishing solution validation are all absent.
