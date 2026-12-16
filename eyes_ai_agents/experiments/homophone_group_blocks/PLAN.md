# N377 — exact binary group-split moves for trained orientation-map recovery

Frozen before new fixtures or fits. N376 completed an inconclusive affine
necessity test. Relevant N375 trained-fivegram orientation solver failed known
message recovery despite much higher true-key scores. Review of the arbitrary
reserve deck ledgers N49/N50/N188/N200..203/N207/N208 found no justified new
simple obstruction to run; no repeat deck fit/source hunt performed here.

Substantive inference change: alpha-beta group moves, as used in discrete
labelling problems. For two characters a,b, jointly reassign a subset of type
variables currently labelled a or b by exhaustively enumerating every binary
split. This can repair several homophone assignments together. No assumption
that distinct types must have distinct letters; not an alphabet relabelling,
single-type heat bath, longer annealing schedule or word insertion.

Model/objective/resources unchanged N375: F166(2*raw+rawpos%2)->English27,
raw[0] external, all1036 canonical cells/1027 characters. Mean N374 quantized
fivegram byte score times training Shannon entropy. Hypothesis only: no language,
alphabet, PT identities or mechanism established. Source and control unchanged.
Train raw[1:floor(2n/3))679 characters;348 reserved, raw0based/headerinclusive/
halfopen. Everything exposed, retrospective split, no blind target claim.

Each fit8starts. Each start uses EXACT N37532sweep full27-option heat bath as
warmup (T2->.02, best ALL candidates retained). Then4 sweeps of all351 unordered
character pairs in random order. For each pair choose all currently-a/b types
if<=12, otherwise12 highest training-occurrence counts (tie lower type index).
Enumerate all2^m assignments by Gray code, including the incumbent. Keep first
best exceeding prior score by>1e-10. Commit optimal group; never decrease score.
No other moves, cleanup, retries, tuning or larger blocks after results. Rebuild
the exact cached score/counts at each group; entropy of two varying counts is
computed directly, not by accumulated floating deltas. Save warmup initial/best/
final+32sweep maps, and all4 group-sweep-ending maps/scores/evaluation counts.
No claim every real candidate is independently rescored or global optimum.

Warmup seeds377100/377110+j; block order377200/377210+j. Fresh natural prose
final20% offsets45000/48000, key/carrier seeds377001/2, otherwise N375 exact
phase-specific83-alias allocation(min2) and legal nonrepeat carrier. No source/
coverage resampling. Both must recover>=314/348 reserve chars before actual
377500/blocks377700 and fixed N370 control377600/blocks377800. Same8starts/all
budgets actual/control. Max4fits32starts:4,589,568 warmup candidate evaluations,
plus at most184,025,088 group candidates(32*4*351*4096).600s between-start guard
UNKNOWN, no model exclusion. Frozen keys written before reserved evaluation;
true-key scores only after selection, never used for fitting.

Preflight TWO tiny all-assignment vectors (5 and7 type variables,32+128 cases)
against Python scalar rescoring; audit exact chosen mask and objective. N375
objective32cases/216conditionals helper preflight reused before warmup. Same
phase-preserving control rechecked: raw/split phase histograms-bigrams-endpoints/
protected repeated4gram paths and changed>=64, training5grams differ. One control
not a pvalue, overlapping windows not independent replications. No target/control
run if gate fails; readable fragments alone not a lead.

Independent checker imports no optimizer: reconstruct natural source, aliases,
carriers, both tiny assignment vectors, all retained map scores and freezes,
initial/warmup/block selection, full text/reserve/gate, code/input/resource/key
hashes and control binding. Can reuse pinned N375 scalar/source-check routines
without calling its main/fit. Ledger entry then only ledger SHA update/verify.py.
Do not use old workspace executable frameworks. Puzzle remains unsolved.
