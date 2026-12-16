# N91: infer banks without copied-word assumptions, given only center

Frozen before tests/fits. Goal remains full Noita solution. This prerequisite
asks if a new repeated-rank objective can infer bank membership on fresh known
keys WITHOUT all previously tested equal-selector windows. It is not an actual
ciphertext fit or original-order/letter recovery. H is explicitly supplied.

Model: n83shared-reset initial deck, fixed insertion, emit selected card then
remove/reinsert; ordinary firsts; no center selection. No alignments. For given
H, raw fixes reserve token histories. Proposed binary banks fix every REPEATED
token's distance and physical selector k-r/k+r, k=leftbank size. First-token
events still require unknown initial order. Objective is number of distinct
required repeated-event left/right ranks, minimized. This is only a necessary
support lower bound, not full compatibility or a language score.

Method: represent82token colors in public label_order (sorted original labels,
transported under controls). First token color pinned0to fix reflection. Eight
random restarts, each20,000single-nonanchor-bit proposals; initialize independent
uniform remaining81bits. Fixed anneal T=5*(0.01**(step/19999)), step0..19999.
Accept nonincreasing cost, otherwise u<exp((old-new)/T); draw u every proposal.
First strictly lowest global cost wins; no truth/known order/active set use,
no tie lexicography or postfit key/suffix selection. Save all new best states,
initials and every1,000proposal checkpoint. No cap constraint is optimized;
planted cap26is generation/evaluation only. A low objective is NOT a key.

Budget per fit:160,000proposals +8initial cost calls=160,008calls;180wall seconds
including preparation/search, parent210startup/serialization with owned process
tree kill/reap. Max4concurrent,8fits total. Stop UNKNOWN at wall/deadline, no
refit/seeds/extension. No native solver or deterministic-time parameter. Heuristic
COMPLETE means schedule completed, NOT globally optimal. Retain wall limits,
counters/history/input/code hashes. No native global proof or search exclusion.

Fresh calibration:4independently generated synthetic full keys, seeds SHA256
N91|20261103|plant|i (first8bytes bigendian). Uniform83card permutation, uniform
depth0..82, random26distinct noncenter active positions, IID26selectors; nine
rows with canonical full lengths. No copy constraints. Use full[0:n-10)946train,
90suffix held from worker. No replacement/truncation if83label coverage fails;
gate fails accordingly. True keys/plaintext/new source seeds absent from worker.
Worker gets raw prefixes/n/H/publiclabel_order and independent algorithm seed
SHA256N91|20261103|search|i only; not fullq/S/suffix/plant seed.

Controls: each case has one global raw/key conjugation with independent known
permutation (seed N91|20261103|rename|i). This preserves ALLcontext/hist/equality/
mechanics under relabeling. Transport public label_order and SAMEalgorithm seed,
full identical fitting/selection budget. Abstract optimizer inputs/trajectories
must agree exactly; these are invariance checks, not independent successes or
negative/significance controls. No Noita fit/statistical claim. Small independent
physical bank enumeration provides exact objective controls, including nontruth
banks. No shuffle that destroys the structural signal is used as evidence.

Preflight:64degree5raw fixtures,2length12rows,random keys/depths/selectors excluding
center; seed9101. All8reflection-pinned bank assignments/fixture compare rank cost
with direct physical replay from a representative initial order at that bank.
Independent checker verifies same physical cost and retained full states. No
full-size planted key/seed supplied to worker or used for proposal/selection.

Evaluation AFTER frozen output: ALL4positive banks must equal planted banks up
to reflection, trainingraw coverage83, and all schedules complete in budget.
Controls must transport exactly; no first-event/order/letter/whole-key success
is claimed. Separately report prefix/suffix REPEATED-event selector accuracy
using best global reflection; never score first events as predicted. This gate
is bank-only capability, not a rewrite of N79/N87 failed full-key gates. If gate
fails, zero actual fits. If it passes, actual unknown-H/order inference still
needs separate calibration and context-preserving same-budget controls.

All source coordinates zero-based/header-inclusive/half-open. Synthetic inputs
are calibration only, never substituted for data/corpus.json. Sole actual corpus
1036SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
is loaded for integrity/full panel lengths only. No actual bank/key/language fit.
Ledger afterward; independently check raw/known-key traces, stored objective
states, selection, budgets, relabel controls, source/input isolation and hashes.
