# N138: fixed-rotation single hold is the previously excluded reserve model

The explicitly completed single-hold hypothesis is exactly the N45/N46/N47
deck family. Its previously proved exclusion therefore applies with the SAME
restrictions:83distinct symbols,82active slots plus1hold, arbitrary COMMON reset
for all panels, at most26globally active fixed selector positions, output then
swap into hold then a fixed active-array rotation, ordinary first cells.
No initialization has been guessed or fitted. This is not an exclusion of
Holdswap Array, larger selector sets, changing rotations, per-panel keys,
special first cells, additional operations or an arbitrary26-letter cipher.

N137's original single-Holdswap post suggests the swap but leaves the rest of
the recipe unspecified. Fixed rotation, fixed active plaintext positions, common
reset and cap26 are OUR explicit hypotheses. The source is not a developer
construction clue or a complete published algorithm. No missing Array semantics
have been supplied and called sourced. This work prevents a duplicate search
under different terminology; it does not establish any new Noita plaintext.

Exact bridge: with hold h and active A, write deck D=[h]+A. Code p selects
D[p+1]. Swapping that card with D[0] then emitting D[0] gives the same output
and state as emitting A[p] then exchanging A[p] and h. Rotating the82reserve
slots while fixing D[0] gives precisely the active-array rotation. This is a
state-by-state identity, not only a similarity of observed patterns. Plaintext
index p maps to nonzero deck selector p+1. Left rotation d equals right reserve
position increment -d mod82; sign is explicitly accounted for.

All82rotations have verified position conjugacies to right-stride representatives
0,1,2,41, in counts1,40,40,1. Every mapping preserves the hold, is bijective,
and satisfies all82position-update equalities (6724checks total). Arbitrary
initial active orders and selector subsets are transported by the same map.
For stride0, at most1+26=27raw labels are reachable. For stride41's two-cycles,
at most1+2*26=53are reachable. The688actual prefix contains all83labels, refuting
those cases. The unit and gcd2representatives are covered by the original
N45/N47target certificates, respectively; no new search or cap enlargement.

Mechanics verification:106656exhaustive words over degree4/5, every initial
permutation/stride, all code subsets of sizes1/2 and lengths0..4;324768output
cells and final states agree between array/hold and deck implementations;
inverse decoding recovers each word. An independent label-position simulator
reproduces the entire trace digest.82fresh known-key examples, one per stride,
replay84952cells;16global renaming transports replay16576cells. These are
supplied-key mechanics and exact equivalences, NOT unknown-key recovery,
independent statistical negatives or language evidence. Three wrong-mechanics
preflight fixtures and three damaged source/conjugacy audit fixtures fail.

Original N45 target certificate freshly replayed:598920tests. Original N47
target class2certificate freshly replayed:381702tests. Their existing independent
checker functions validate each original proof; no producer/search is rerun,
and no historical file is overwritten. Both cover all83initial hold labels,
including direct forbidden-first-hold branches. All their report-bound local
file hashes and original report/checker/audit bindings still agree. Old
preflights, controls and full dependency proof trees are NOT all replayed in
N138; their hash receipts are checked. The baseline verifier alone is not this
proof replay. New independent checker validates mechanics, source/conjugacy
receipts and scopes; it does not supply a second newly written UNSAT checker.

Audit PASS_INDEPENDENT_SINGLE_HOLD_BRIDGE_AND_TARGET_PROOF_BINDINGS. Exact
producer/protocol/corpus/source/key/report/checker and old evidence hashes are
in report.json/audit.json and sources.json.gz. Commands: uv run --no-project
python -X utf8 -B experiments/single_hold_bridge/run.py and check.py.
No external code, old workspace executable dependency, web fetch, plaintext
alignment, optimization, unknown-key search, letter map or actual fit.

Full sole corpus data/corpus.json1036cells unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
688prefix[0:floor(2*n/3)),348suffix unused in target proof. Coordinates zero-based,
header-inclusive, half-open. All actual data exposed; this is retrospective
deduction. No historical mechanism/key/language/meaning/solution established.

Next work must be genuinely outside the transported scope and independently
motivated. Do not retry single-hold fixed rotations under a new name, enlarge
selector cap or change header/reset policy to rewrite this result, or present
the incomplete Array proposal as refuted by a single-hold bridge.
