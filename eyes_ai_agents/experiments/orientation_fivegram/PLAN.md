# N375 — trained fivegram recovery for orientation-dependent homophony

Frozen before source normalization, fixtures, model scoring or fitting. N374
provided a real trained English27 fivegram table; N370's two-orientation model
was unresolved because its local character/word solver failed calibration.
This is a new trained objective, not more budget for that failed scorer.

Hypothesis: raw[0] external, each remaining output decodes through shared
F(2*rawvalue+rawposition%2) -> one of uppercase A..Z plus space.166 unconstrained
map entries; distinct entries may share letters. No assumed equal plaintext
windows, no other periods/transforms/alphabets/header policies. This test cannot
exclude digits/larger alphabets, other languages or general dynamic mechanisms.
All1036 canonical cells retained,1027 outputs. Coordinates raw0based/headerinclusive/
halfopen. Train raw[1:floor(2n/3))679 chars; reserve348. All target/prose exposed,
retrospective evaluation. Never use reserve to choose key/settings.

Objective: mean quantized byte score of within-panel fivegrams multiplied by
global training character Shannon entropy in bits. Exact27^5 N374 table,
SHA04e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8.
This is a declared heuristic, not normalized likelihood or complete AZdecrypt.
No lexical score/cribs. Initial character distribution from first70% of cached
English Gutenberg source after body extraction, uppercase ASCII letters retained,
all other characters replaced by space, space runs collapsed and ends stripped.
Resource trained on other data; no claim source independence authenticated.

Each fit8starts32sweeps; every sweep visits all166 types in random order,
evaluates all27 replacements, and draws using exp((score-max)/T). T decreases
2->0.02 exponentially over32sweeps, constant within sweep. Retain best of ALL
evaluated candidates including those not sampled. No other moves, polishing,
retuning, retries or alphabet search. Each fit1,147,392 candidate evaluations.
Record initial, every sweep-end, best and final map/score; select training best,
write frozen key before reserved output.600s between-start guard gives UNKNOWN.

Two fresh natural-prose plants, normalized final20% offsets39000/42000, seeds
375001/2. Allocate83 raw aliases independently per parity, min2 per occurring
letter then maximize frequency/(aliases+1) tie lowerchar; shuffle labels once.
Random IV; uniform aliases excluding preceding raw label. No coverage conditioning,
replacement or resampling. Both must recover>=314/348 reserved characters before
actual375500 and the unchanged N370 phase-preserving control375600. Fit seeds
375100/375110. Max4fits32starts4,589,568 candidate evaluations. Failed recovery
is solver failure/UNKNOWN for this cipher hypothesis, not exclusion.

Control fixed N370 control.json before this search: preserves phase-labelled
split/full counts/bigrams/endpoints and repeated raw4gram multiplicities/protected
copies. Recheck invariants and changed>=64; fivegram counters must differ. Same
fit/selection budget actual/control. One conditional comparator is not a pvalue.
Coherent full text and independent predictions/meaning required for any lead.

Preflight32 fixed random tiny objectives and8 all27 one-type-delta vectors vs
independent Python scalar scores; codec inverses and phase-control invariants.
Checker imports no optimizer: reconstruct source/alias/carrier seeds, all retained
map/objective scores, frozen selection, complete output, reserved metrics/gate,
byte/corpus/source/code/key hashes. Check all1036 triangle orientations via pinned
N370 checker physical() only; do not rerun its fits. No claim every random sample
or global optimality. Record true-key training score only after selection, no refit.
Append ledger/update only ledger SHA/verify.py. Old workspace unused.
