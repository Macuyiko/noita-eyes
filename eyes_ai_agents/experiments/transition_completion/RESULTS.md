# N71 — regular-transition prerequisite survives; additive autokey unresolved

**No exclusion, key or plaintext.** The target, all 16 unchanged N44 controls
and all 32 supplied-key positives admit loopless regular-transition completions
at every frozen cap 26/27/30. All 147 systems return necessary-relaxation
witnesses. Independent audit passes; this is not additive autokey compatibility.

## Conditional argument and exact test

For the hypothesized deterministic-increment cipher
`q(current)=q(previous)+s(letter) mod83`, each distinct nonzero increment defines
a permutation of the 83 raw states, with no fixed point. Different increments
give different successors and predecessors at every state. Their union is
therefore a simple loopless L-regular directed graph, containing all observed
raw transitions. This is a necessary consequence, not a cipher observation.

The converse holds only for the **relaxation**: a loopless L-regular digraph
decomposes into L edge-disjoint derangement permutations. Regard it as a
bipartite graph from previous to current states. For any left subset U, its
L|U| edges enter at most L|N(U)| edge capacity, so |N(U)|>=|U|. A perfect
matching exists; removing it leaves an (L-1)-regular graph and permits induction.
These permutations need not commute or be 83-cycles, both mandatory for
conjugated nonzero translations modulo prime 83. No q/s follows from this
decomposition. A smaller r-regular completion can be padded to cap L<=82 by
extracting matchings from its regular off-diagonal complement; hence a failure
would exclude at most L in this precise family, not just exactly L.

After literal loop/degree screening, one integral maxflow fills row deficits
`L-outdeg(u)` and column deficits `L-indeg(v)` using only absent off-diagonal
edges of capacity one. Required flow is `83L-|E|`. A shortfall supplies a
literal cut capacity below that value. A full flow supplies all added edges
and a complete perfect-matching decomposition. The independent checker needs
only the source graph, regularity/permutations or cut inequality—not trust in
the producer's maxflow search. No heuristic, native solver or time cap is used.

## Actual and control outcomes

All 1,036 canonical symbols are loaded unchanged. Only each panel's
`[0:floor(2*length/3))` prefix enters the test: 688 transitions, including
**hypothesized** previous-raw-0 resets, no cross-panel joins. The 348 suffix
cells do not supply constraints or a predictive diagnostic. The inherited
control construction uses full split histograms and known context masks; all
target data was previously exposed. This is not an untouched historical test.

The target prefix has 547 distinct directed edges; maximum outdegree is 15,
maximum indegree 16. These are observations under the stated reset-edge
construction. The model-conditional degree lower bound is 16, below every cap.

| Target cap | Required flow | Achieved flow | Completion | Saved derangements |
|---|---:|---:|---|---:|
| 26 | 1611 | 1611 | SAT relaxation only | 26 |
| 27 | 1694 | 1694 | SAT relaxation only | 27 |
| 30 | 1943 | 1943 | SAT relaxation only | 30 |

All 16 controls pass all three caps as well; their maximum in/outdegrees range
14–16. They are the exact unchanged N44 context/copy/count-preserving controls,
regenerated and hash-checked against the original index. Same rules, caps,
source/reset scope and finite flow/decomposition budget apply to every case.
They are not independent sources; survival yields no positive mechanism signal,
control rank or p-value. No alternate cap, reset or header policy is tested.

All 147 full-size systems use a complete flow and decomposition; no full-size
degree rejection, cut exclusion, UNKNOWN or timeout occurs. In total 4,067
derangement factors certify the completed regular graphs, not 4,067 independent
supports. The 49 gzip case artifacts total 1,004,312 bytes. Producer plus inline
certificate checks take 8.480535 seconds, excluding preflight and standalone
audit. None is a q/s key or a letter assignment.

### Concrete boundary of the returned target witnesses

A post-run, read-only diagnostic examines the **first** saved factor and the
**first two** factors at each cap, without changing the completion or choosing
a more favorable factorization:

| Cap | Cycle lengths of first factor | First two factors commute? |
|---|---|---|
| 26 | 39,44 | No |
| 27 | 4,6,10,63 | No |
| 30 | 3,10,12,17,41 | No |

Thus these particular saved decompositions cannot themselves be conjugated
nonzero mod83 translations. This does **not** refute the existence of a different
commuting factorization or another additive completion of the observed graph.
It explains concretely why a regular completion must not be promoted to an
autokey witness. The diagnostic is not a new search, criterion or cipher test.

## Capability, soundness and independent audit

- All 64 loopless n3 digraphs at caps 1/2 and all 4,096 loopless n4 digraphs at
  caps 1/2/3 are exhaustively checked: 12,416 graph-cap cases. Independent
  containment in every enumerated regular supergraph agrees exactly: 5,706 SAT
  witnesses, 6,431 degree exclusions and 279 cut exclusions. Tiny gzip evidence
  totals 77,377 bytes. No replacement or budget extension.
- Eight real artifact mutations reject bad source/degree/cut, duplicate factor,
  fixed point, missing observed edge, combined cap/reset scope change and
  UNKNOWN-as-exclusion. The combined scope negative does not isolate each field.
- All 32 fresh supplied q/increment/plain fixtures physically replay 1,036 cells
  each (33,152 total). Each observed prefix edge lies in its supplied 26-regular
  cyclic graph. Adding smallest unused nonzero increments verifies the known
  cap-27/30 graphs. All 96 positive decisions survive. This checks soundness,
  not blind key or meaningful plaintext recovery. Unobserved labels remain in
  all 83-variable systems; no coverage retry occurs.
- Sixteen raw-label renamings fixing reset 0 transport positive 0's supplied key,
  observed graph and padded true graphs. These are invariance checks, not 16
  additional fits or recovered keys.
- Standalone `check.py` imports no producer or maxflow. It regenerates all
  positives/controls, checks hashes and literal earliest-cell edge provenance,
  exact model/cap/reset/coordinate scope, all degrees, partial integral flows,
  cut capacities, complete regular graphs, every derangement factor and
  coverage, all 12,416 tiny oracle decisions, physical keys, renamings and 147
  case decisions. All source coordinates are zero-based, header-inclusive,
  half-open; a reset predecessor is explicitly not a corpus position.

The audit passes its scope. It is separate same-agent code, not human replication,
historical authentication, an additive-key recovery or semantic validation.
No execution/dependency/audit failure occurs and no original report is revised.

## Commands and bindings

```text
uv run --no-project python -B experiments/transition_completion/run.py --preflight
uv run --no-project python -B experiments/transition_completion/run.py
uv run --no-project python -B experiments/transition_completion/check.py
uv run --no-project python -B experiments/transition_completion/summarize.py
uv run --no-project python -B verify.py
```

Writers refuse overwrite; the producer checkpoints only its own running index.
Original result retains audit-pending status and the separate audit supplies
verification. `summarize.py` is a post-run read-only reporter.

| File | SHA-256 |
|---|---|
| `PROTOCOL.md` | `645f3d2df603e9fb69a0c13f08225ee76a65465ac3eedc542b8e350afee99fbc` |
| `engine.py` | `2903ae9046eea1b9a570f493b89180a6a5e48f02e4e5c72d397e08fab3dfcdec` |
| `inputs.py` | `ac5d2f69e5786ca9c8db3eec70fc4f243e1bca480acc97deaaaa5db2ab1551a7` |
| `check.py` | `1c2ccca7de772b1bb9e2f1aae8e0974d694de518e1f08b25f8c4cc90d7f9d203` |
| `run.py` | `c5a7ab5dc50a11e1da78ea1012c814dba1fcfe295fe6d8eda73c9f38ff67c2a1` |
| `summarize.py` | `71a24eb6f7cb5e9bda753aada45781fd5df0a34123d26755b788531c02cfadb8` |
| `results/transition_completion_preflight.json` | `e5588fae49d17146a1297cf76da3fa3bc536e9bea6aa0b61ce72c6d978fedd3d` |
| `results/transition_completion_tiny.json.gz` | `c98a93651ddebdd8df7599de771886365445dbf08d6326855937fc7ac5f27ff7` |
| `results/transition_completion.json` | `8b9c136589cd9e01cd67530dadb3230066f4876e3be9be9a505d01679b7e5f86` |
| `results/transition_completion_audit.json` | `0b326c41c546e07172c97767553496582e5acb7699ba288f10bcb9b878849696` |

Code paths are relative to `experiments/transition_completion/`. The indexes
pin all code/input dependencies, the tiny archive and all 49 full case archives.
Every case binds full/prefix raw bytes and sources; positive fixtures include
exact key/plain/raw hashes. Completion-permutation bytes are bound by their
archive hashes and are not described as historical keys.

The sole canonical analysis corpus remains `data/corpus.json`, all 1,036 cells,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
No language fitting, suffix prediction, actual key optimizer, HTTP, external
solver, old executable dependency, OS changes, commit or push occurs.

After a reviewed ledger-only manifest update, baseline verification passes
14 tests, 24 hash-pinned files and 85 scoped ledger entries. It does not
revalidate every historical report or certify a decryption.

## Remaining goal

The deterministic-increment additive family remains unresolved, not confirmed
compatible. The free position-clock family is a different unresolved model.
No actual mechanism/key, independently meaningful all-nine plaintext or
distinguishing full-solution validation is recovered. Previous failed/invalid
recovery gates remain unchanged. The full goal stays active; this necessary
test's completion is not the puzzle's completion or an overall blocker.
