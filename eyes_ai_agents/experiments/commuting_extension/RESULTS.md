# N76 — the three registered maps have no finite commuting extension

**Exact conditional exclusion, not a decryption.** The same three registered
window maps cannot extend to three commuting permutations on ANY finite hidden
alphabet. Extra unseen states, including a125-state alphabet, do not repair
these particular constant-map premises. This does not establish that the
historical cipher implies them, identify a noncommuting cipher, or recover any
key, language or plaintext. N75 and all earlier outcomes remain unchanged.

## Scope and new question

N01 excluded a common83cycle; N04 excluded a common conjugate of AGL(1,83).
N76 does not refit those searches. It removes restrictions on carrier size,
permutation orders, orbit count and the existence of unobserved states, but
requires **commutation** of the three fixed maps. It is neither a full cipher
model nor an assertion that the aligned plaintexts or selector words are equal.

The fixed, previously exposed source windows are:

```text
generator0: E2[39:71] -> E2[74:106]
generator1: E4[57:90] -> E5[58:91]
generator2: E4[68:102] -> W4[71:105]
```

All positions are zero-based, header-inclusive, half-open. The first
floor(2L/3) pairs per relation give65 prefix source edges; all99 pairs are a
separate full-window diagnostic. Duplicated occurrences are source terms, not
independent replications. No additional windows, seams or favorable projections
are selected. No untouched historical holdout or frozen plaintext forecast is
available; the prefix already contradicts the hypothesis.

## Exact result and source-grounded certificates

In each connected observed component, tree paths assign integer exponent
vectors g_v in Z^3. Cycle vectors generate a lattice H. If g_u-g_v belongs to H,
commutation forces distinct observed labels u and v to be the same state.
`THEOREM.md` proves necessity and the converse abstract finite-extension
existence criterion, allowing separate stabilizers for separate components.
Cycle lattices are NEVER incorrectly merged across components.

| Quantity | Prefix primary | Full diagnostic |
|---|---:|---:|
| Source paired cells | 65 | 99 |
| All83-label graph components, including isolated labels | 30 | 15 |
| Obstructed component vertices | 47 | 68 |
| Distinct nonzero cycle vectors in that component | 3 | 15 |
| Forced unordered equal-label pairs | 259 | 2278 |
| First retained certificate | labels3=7 | labels0=3 |
| Source terms in that certificate | 14 | 22 |

The prefix component's integer row-lattice basis is:

```text
[1,0,3]
[0,1,0]
[0,0,4]
```

Its quotient Z^3/H has order4 (indeed cyclic4). All47 distinct labels of that
component would have to fit in an orbit of at most4 states. In the full
diagnostic H=Z^3, forcing all68 labels of its component to a single state;
2278=68*67/2 is a dependent consequence, not2278 independent confirmations.

The primary14-term certificate below uses actual prefix source occurrences.
Let an edge's boundary be e_v-e_u. Multiplying by its coefficient and summing
gives e_3-e_7, while each generator's total coefficient is zero:

| Coefficient | Generator | Raw u->v | Source positions |
|---:|---:|---|---|
| -3 | 0 | 47->22 | E2[42] -> E2[77] |
| -1 | 0 | 80->11 | E2[44] -> E2[79] |
| +1 | 0 | 63->65 | E2[51] -> E2[86] |
| -1 | 0 | 31->18 | E2[54] -> E2[89] |
| +4 | 0 | 45->3 | E2[58] -> E2[93] |
| -1 | 1 | 45->34 | E4[59] -> E5[60] |
| -1 | 1 | 47->7 | E4[61] -> E5[62] |
| +3 | 1 | 18->45 | E4[74] -> E5[75] |
| -1 | 1 | 43->80 | E4[76] -> E5[77] |
| -4 | 2 | 18->47 | E4[74] -> W4[77] |
| +1 | 2 | 43->34 | E4[76] -> W4[79] |
| -1 | 2 | 63->31 | E4[80] -> W4[83] |
| +1 | 2 | 65->11 | E4[85] -> W4[88] |
| +3 | 2 | 3->22 | E4[89] -> W4[92] |

This is an INTEGER identity, not modular83/125 arithmetic, a numerical fit or
an identity-filled unobserved path. Its canonical-JSON certificate SHA256 is
`c6cef7b4201498271f7102fdf9428aa3670172a83a7b815fa34e08089b87851b`.
The full22-term certificate and every forced pair are retained in the details;
full certificate SHA256
`e085788d3aa3145fcf1e06556b903559fa1edfc57027b1dae199b38bb895f820`.
Certificates are deterministic first pairs, not post-evaluation minimized proofs.

## Calibration, controls and what they do NOT establish

All frozen preflight tests pass before actual/control analysis:

- 256 integer-lattice fixtures /4096 queries, with2012 memberships and exact
  integer combination checks; independent rational-rank/minor-gcd oracle agrees.
- 128 supplied-group positives: cyclic5/7/25/83, (Z5)^3, Z4xZ6 and (Z2)^4;
  observed-state counts2..125. All survive, including sparse/disconnected cases.
  Recovered tree exponents reconstruct every supplied-group coordinate
  difference. This is structural relation recovery, NOT blind key recovery.
- 16 full1036-cell nine-panel overlapping-window fixtures: all supplied
  translations and source cells replay; no false obstruction. These fixtures
  are NOT complete language/no-double cipher plants and never replace the
  canonical analysis corpus.
- 64 exhaustive bounded n3/n4 commuting-permutation oracles:52 bounded SAT
  cases survive universally;12 bounded UNSAT cases are also universally
  obstructed. No random bounded/unbounded gap occurs in those64 fixtures.
  A separate explicit3-observed/4-total-state example DOES have such a gap:
  no3-state completion but a finite extension. On states0,1,2,3 take
  T0=(0 1 2 3), T1=T0^2, T2=identity, observing only0,1,2 and edges
  T0(0)=1,T0(1)=2,T1(0)=2,T1(2)=0. The negative gate
  ensures bounded UNSAT is not promoted to universal exclusion.
- Eight damaged-artifact gates reject bad edge/generator sum/boundary/basis
  coefficient/membership/component merge, bounded-UNSAT promotion, and a missing
  canonical corpus cell.

The actual plus16 unchanged pinned N44 controls receive both analyses, with
identical algorithms and all-pairs budgets. Every control also has259 prefix
and2278 full forced pairs. **These controls leave ALL65/99 input edges exactly
unchanged.** Although they change212..249 cells elsewhere, they supply NO new
sensitivity or statistical specificity evidence for this test. They are not
independent confirmations or a meaningful commutation-null rank comparison.
The exact source certificate, not a control ranking, establishes the exclusion.
The16 additional global raw-label permutations preserve all forced pairs up
to relabeling; these are invariance checks, not statistical alternatives.

No recovery gate is weakened, no fixture replaced, no timeout/UNKNOWN occurs,
and no variant, modulus, carrier-size cap or extra fitting budget is selected
after the outcome. All34 actual/control and32 invariance analyses finish.

## Independent audit and execution

The standalone checker imports neither engine nor producer. It independently
extracts source cells, uses DFS rather than BFS, and replaces producer Bezout
row reduction with Fraction rank plus gcds of integer minors. It checks every
forced pair, basis/cycle-span equality, exact source-edge certificate sums,
separate components, seeded saved fixtures/supplied keys, bounded permutation
oracles, controls and scope/hash bindings. All pass. A separate read-only
reporter additionally verifies complete sequential fixture IDs and frozen
preflight counts. Same-agent separate code is not independent human replication.

No failed experiment/audit invocation occurs. One malformed patch envelope is
rejected before any file change or execution; it is not an experiment outcome.
The fixed producer/checker/theorem/protocol remain unchanged after execution.
Original index audit-pending status is retained; the separate audit records
completion rather than overwriting it. Completed writers refuse overwrites.

```text
uv run --no-project python -B experiments/commuting_extension/run.py
uv run --no-project python -B experiments/commuting_extension/check.py
uv run --no-project python -B experiments/commuting_extension/summarize.py
uv run --no-project python -B verify.py
```

Producer plus inline checks:7.244469seconds, including1.024144second preflight;
standalone audit/report time is not included. Details gzip526,508bytes.
No HTTP, language/plaintext/key fitting, native cipher solver, old executable
dependency, commit or push. Proof and code use standard-library exact integers.

## Exact bindings

| Artifact | SHA256 |
|---|---|
| `PROTOCOL.md` | `5c1ab0824d3fed32c28a64f25291cfbdfac2b4163e1fa0697ef5026f29ca9176` |
| `THEOREM.md` | `fd52fc39fb51b13952a34442dc64d11c63f7eb9718066ad49ea018ca2f9532b0` |
| `engine.py` | `af5503af779430950f1f8bd374fda4af342d15886ac1209d8e3950476e8d1762` |
| `run.py` | `b50a03eb5472e37a0b73b949d33d6cab379c88c4eb3ab23551c721886337909d` |
| `check.py` | `042cf592c28e81f7603c961bf22700516479e152aa16b55df16e685ac5abb799` |
| `summarize.py` | `88cf0670e7b65eb8ddd7062bf01e96b3ba37df78fdd9296778be932040723e6e` |
| `results/commuting_extension_preflight.json` | `35299154ae8c8b843f24bc31d6580ff9ab1a456594ed725f6cef46690ee4e261` |
| `results/commuting_extension_details.json.gz` | `465f452f2a3b0b190b5c73db6e2d70601c1f9b6bcea66d05925046dde908c4f8` |
| `results/commuting_extension.json` | `a33b12e6032a9c6d8bb51d7d893dc438ae57d651a83d9f546a2ba658ad7fa01b` |
| `results/commuting_extension_audit.json` | `bc27392edbd07672023967c30f700cb55a1fb4c7999e99d113e59803907d35e1` |

Unprefixed paths are relative to `experiments/commuting_extension/`. The index
pins protocol, theorem, code, preflight, details, corpus/relations and N44
dependencies. Supplied positive keys/maps, raw fixtures and all controls carry
exact canonical-JSON hashes or full hash-bound bytes. No historical key exists
to hash. All1,036 canonical symbols are loaded from the sole analysis corpus
`data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Generator coordinates, hidden-state coordinates and fixture indices are not
ciphertext positions. No corpus or core baseline file is changed.

## Full-goal audit

| Required deliverable | Current evidence |
|---|---|
| Actual mechanism/key and complete nine-panel decoding | NOT ACHIEVED. Conditional fixed-map commutation exclusion only. |
| Independently meaningful full plaintext | NOT ACHIEVED. No plaintext produced. |
| Independent distinguishing solution validation | NOT ACHIEVED. Exact obstruction audit, not a solution replay/prediction. |

The next substantive work must identify a viable complete mechanism or new
construction/meaning evidence, not reinterpret this negative result as proof
of a deck cipher or introduce convenient window premises. Commuting ciphers
that do not imply these three constant maps are not excluded. The full goal
stays active and unfinished.

After the reviewed ledger-only manifest update, baseline verification passes
14 tests,24 pinned files and90 scoped ledger entries. A separate guard confirms
all frozen N76 dependencies unchanged and the ledger through N75 byte-identical.
These consistency checks do not revalidate every historical experiment or
establish a solution.
