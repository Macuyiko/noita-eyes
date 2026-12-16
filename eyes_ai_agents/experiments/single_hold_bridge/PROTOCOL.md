# N138: exact single-hold/deck bridge and scoped certificate replay

Frozen2026-11-04 before experiment. N137 supplies a single-hold swap idea, but
no complete rotation/encoding recipe. We explicitly ADD these model assumptions:
83distinct symbols in active array A of length82 plus hold h; arbitrary common
initial state reset for every panel; plaintext codes are fixed active indices
in one unknown shared S, |S|<=26; output A[p], exchange A[p] with h, then rotate
A left by fixed d. All d=0..81, ordinary first symbols, no additional operations.
This is a LOCAL hypothesis, not a sourced complete implementation, developer
clue, Holdswap Array, or all26-letter/homophonic ciphers.

Map physical deck D=[h]+A, selector=p+1; swap D[0] and D[p+1], emit D[0],
rotate reserve left d while fixing top. This should be exactly N45/N46/N47's
already-excluded cap26 fixed-stride family, for arbitrary common initial state.
Question/falsifier: any output/state mismatch disproves the bridge; any failed
old certificate binding/replay prevents transferring its exclusion. No new
search budget, altered alphabet cap, header exception or reinterpretation of
old failed gates. Baseline verified after ledger entry.

Recovery/controls: no unknown-key or language fitting. Exhaustively compare both
physical implementations at n=4,5, every initial permutation and stride, every
active code subset of sizes1,2, all code words of lengths0..4. Check independent
inverse decoding and complete final states, not only output labels. Include
wrong-rotation/wrong-emission/duplicate-card negatives. Generate82fresh full-size
known-key cases, one per stride, seed138000+d, random26indices/reset, canonical
full panel lengths; supplied-key mechanics only, never call it recovery.
16globalrawrenamings preserve repeat structure and both implementations; exact
equivalences, not statistical negatives. Same comparisons all cells/no fitting.

Replay original N45 target certificate using its existing independent checker
function and original N47 target class2certificate likewise, no old producer,
no overwrite of historical evidence. Check all report-bound local hashes and
stored independent audit report/checker bindings. We do NOT rerun all old
preflights/control searches or dependency histories. Report exact target replay
scope rather than a claim of complete historical revalidation. Degrees0/41
refute by observed83prefixlabels > orbit capacities27/53. Verify an explicit
position conjugacy of EVERY82stride to its gcd representative0,1,2,41, covering
all42previouslyexcluded0/1/41strides plus40class2strides. All initial holds/active
orders are already universally quantified in the target certificates.

Budget finite enumerations above, one replay of each target proof, no optimizer,
timeouts or web requests. No fits/keys/plaintext/suffix predictions. Original
certificate scopes must remain unchanged. A failed check stops transfer and
is recorded rather than patched into an exclusion. Own derivation checked
independently by a literal position-table/token replay and source-bound receipts.

Corpus sole actual input data/corpus.json, full1036symbols SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Use canonical688prefix[0:floor(2*n/3));348suffix unused in targetproof. Coordinates
zero-based/header-inclusive/half-open. Actualdata exposed, retrospective proof.
Historical original report hashes: N45f74145dcdead24ba3d52a59c253f0a0975ab375ed857cce9318923eec40c08c8;
N4780f4d08049762dbf25054439ef679d64868819b335dec43dca667cc2584e1f26.
