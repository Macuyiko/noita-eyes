# Mixed two/four-output cancelling alphabets fail a verified necessary condition

N830: **UNSAT**, with an independently checked DRAT proof. The Eyes cannot be
explained entirely by the tested cancelling two-/four-output blocks under one
shared neighbour map, even with unknown block boundaries and external cells.
No plaintext alphabet, letter mapping, language or word-equality policy is used.
This does NOT exclude general Naugam, occasional resynchronizations, longer
blocks or arbitrary per-message neighbour orderings.

This is a separate, broader family motivated by N828's four-swap collision
catalogue; N829's two-output exclusion is unchanged. Each plaintext symbol may
select any Naugam head word of length2 OR4 whose swaps cancel, leaving only the
normal rotation by L*S. Four-output words include crossed/nested cancellations,
not just two adjacent cancelling pairs. Read windows/dictionaries are not fitted.

## Why the map/tiling condition is necessary

With83cards and fixed nonzero D, the original D-neighbour map P is one83-cycle.
Pure rotations preserve it. A two-output block XY requires P(X)=Y. For a
four-output block ABCD without adjacent doubles, at least one is necessary:

```text
P(A)=B and P(C)=D
P(A)=C and P(B)=D
P(A)=D and P(B)=C
```

Remove the rotation clock and normalize nonzero D to1. Four swaps on the83-cycle
give identity exactly in three edge-word cases: a=b,c=d; a=d,b=c; or a=c,b=d
with disjoint edges a/b. This follows by equating the two-transposition products:
identity, an oriented3-cycle, or two disjoint2-cycles. The available cycle edges
have no triangle supplying another3-cycle factorization. Adjacent-edge nested
cases create adjacent repeated outputs; all actual adjacent outputs differ.
The remaining cases give the three directed P-pairings above.

Before target fitting a C literal-swap checker enumerates ALL47458321edge words,
comparing actual identity to that factorization criterion:20335identities,
20086without adjacent repeated output, zero formula/pairing counterexamples.
Independent Python checks every edge word on5/7/11cycles and physically replays
the20335structural83-cycle identities. Rotation/position/label gauges make this
a necessary condition for any nonzero D, S, head window and cancelling2/4macro
alphabet in the stated shared-ordering model. D0 is outside scope.

## Unknown segmentation, generous boundaries, relaxed permutation

Every full panel has one contiguous path tiled by length2/4 blocks. Prefix and
suffix may independently have0..3unmodelled boundary cells; there are no interior
drops. This permits fixed2, fixed4 and mixed alphabets, with every possible
segmentation included. All1036 actual cells are loaded; boundary choices are
explicit variables, not silently cropped data.

The CNF weakens P to ANY fixed-point-free permutation, allowing multiple proper
cycles. It omits the physical head-window constraints and fixed plaintext codebook.
Any real shared83-card neighbour ordering supplies such a P, so UNSAT of this
relaxation is sufficient for rejection. Arbitrary initial deck rotations per
panel preserve P and are covered; independent shuffled neighbour orders are not.

The formula has30522variables and71977clauses. Complete DAG flow constraints
give exactly one path between the selected boundaries, with one permitted tile
choice at every visited vertex. Row/column exact-one constraints give P. No
solver options, phases, cycle constraints or encoder are changed after evaluation.

Actual CNF SHA256:
44a261013962a675e695895e61f154d80fe18d68bb84ec604548e74c3c16bef2.
ASCII DRAT proof350912bytes, SHA256:
60fbb26a5a40ab5a0e16fc78596fa967d1888238d8a85d7413fdfaa565f67b02.

## Controls and verification

Two fresh full physical controls830000/1 use37macro symbols each, p83/D33/S8/K41.
Source0 has19crossed/18nested four-output inputs; source1 has12two-output,
13crossed and12nested inputs. Common random decks, variable external prefixes
and permitted trailing partial blocks match raw panel lengths. No coverage
filtering/resampling. Every complete macro is literally checked to rotate the
entire deck by L*S, and all2048 encoded physical events are replayed. The24
remaining control boundary cells are external, not encrypted events.

Both source known P/path assignments extend to ALL30522Booleans and satisfy
every clause. Unknown solver calls also return SAT; every returned literal is
checked and its complete permutation/path decoded. Those abstract SAT models
are not recovered physical keys or plaintext.

Before full calls,120fixed small3/4/5label cases agree with enumeration of all
derangements and possible tilings. The independent auditor checks all these
again, independently regenerates EVERY clause/variable/group of all three full
CNFs, and verifies both supplied and native source assignments. Sequential
at-most-one encodings are checked for every size2..82:91881forced pairs reject
and3483zero/singleton patterns accept, proving their full input semantics.

Existing upstream Kissat4.0.4 from N824, default options/seed, --time=60,
--no-binary, external90s guard,1CPU/32GiB container. This small proof-producing
condition test is not an unchanged single-worker full-key recovery retry.
Source0 SAT4.451s, source1 SAT0.630s, actual UNSAT0.593s including container
startup/teardown. No timeout, OOM or external stop. Total runner7.166s.

[DRAT-trim](https://github.com/marijnheule/drat-trim) verifies the emitted proof
in1.241s; independent audit repeats proof checking to a separate log in1.219s.
It identifies25449input clauses and4268lemmas in the proof core, including3265RAT
lemmas. Native UNSAT alone is not used as the exclusion evidence. Proof-checker
binary SHA256cd39e271250c054bab448e08f0ddc5adbb3df6f7862748033570a907aa52bc14.
Independent full audit PASS,2.372s. Solver/checker/input/key/code/CNF/proof hashes
and complete logs are retained. Identity checker compiler/build in build.json.

## Limits and reproducibility

This rejects only WHOLE messages consisting of the stated cancelling2/4blocks
with one common D-neighbour map and at most3external cells at each boundary.
It does not reject occasional such blocks, long cancelling words, general
one-output Naugam, arbitrary2/4-output codes, changing D/neighbour order, or
other hidden-state recipes. No unknown-key recovery, forecast, language,
statistical p-value or solution is claimed. All actual data were exposed.

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw zero-based/header-inclusive/half-open coordinates; each tiling is explicit.
Commands:

```text
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/reset_block_tiling/preflight.py
uv.exe run --no-project python -B experiments/reset_block_tiling/run.py
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/reset_block_tiling/check.py
```
