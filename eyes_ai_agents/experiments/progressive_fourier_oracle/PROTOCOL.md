# N162: supplied-phase Fourier initialization for shared-order/support recovery

Frozen before new source generation or fitting. Diagnostic model is unchanged:
c_m[t]=C[(p_m[t]+beta_m+t)%83], arbitrary shared q=C^-1, supportS<=37,
q0=beta0=0, first symbol ordinary. TRUE beta is supplied; q/S/codes/trueK are
withheld. This oracle isolates the ordering/support inference bottleneck, not
blind whole-key recovery and not a rescue of N161's failed phase objective.

For each rawc, form A[c,r]=count of prefix observations at r=(t+beta_m)mod83.
For k1..41 form z_c=sum_r A[c,r]*exp(2*pi*i*k*r/83). Under the model a coherent
phase can reflect k*q(c) plus a common support coefficient; finite data and
carrier conditioning may spoil it. Proposed initialization only, not a theorem
of recovery. Phase calculation uses scalar fsum cos/sin over residue bins;
abs(z)<=1e-12 maps to phasebin0, otherwise phase turns quantized to nearest
1e-12 modulo1, then (phasebin,rawlabel) sorted. Set q(c)=rank(c)*inverse(k)mod83,
subtract q(0). All41 modes retained; no target-selected frequency/sign/subset.

Equal-budget ablation:41random q initializations, q0=0, RNGseed162, generated
once before Kscan. Both arms use allK1..37 and SAME41initialorders/K,32sweeps
each. InitialS=topK decoded histogram, ties numeric. Each sweep exact whole-q
assignment at fixedS/TRUEbeta, preserve q if already optimal; then topKsupport,
ties prefer previous membership then numeric. No phase optimization, support
exchange or early fixed-point stop. 48544assignments/arm,97088/worker. Best
prefix key by(errors,K,q,beta,S).600s safetybetweenstarts; UNKNOWN not exclusion.
No claim of causal improvement from comparison to different N159 sources.

Fresh sources seeds162001..162004/K26,37,26,37; conjugates162100..162103 via
unchanged N153 generator, explicit previous-output rejection for carrier choices.
Generate all8 BEFORE fitting; no resampling or coverage conditioning. Input
worker only n83/cap37/prefixes688/truebeta/seed162/sweeps32/seconds600, no q/S/
codes/source seed/suffix348/trueK. Full1036 source shape from sole actual
data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All actual target data previously exposed. No actualfit in this protocol.

First original AND conjugate complete both arms, then evaluate frozen keys.
Fourier gate exactq+S and348suffixcodes on BOTH. If either fails, remaining6
workersUNRUN; random arm diagnostic only cannot change gate. If first pair passes,
continue remainingpairs samegate. Even allpasses show ORACLEphase component
capability only; no supplied beta exists for Eyes. Globalrenaming equivalent,
not independent negative/statistical replication. No pvalues.

Preflight before actualsource: N15132tiny exhaustive q/support fixtures plus
16n7 complete-period constant-code supplied-key fixtures whose Fourier phases
must recover q for ALL3 modes (gauge0), independently physically replayed.
Checker noNumPy/fitter: independent occurrence-sum Fourier features/quantization/
orders, randominitRNG, physicalsource regeneration, all saved restart winners/
last chosen q assignment duals/histograms/ties/finalselection. Earlier32sweep
intermediates not independently dual-certified. Three damaged actual key/cost/
input artifacts rejected. Full key/source/input/helper/code hashes in receipts.
Keep oracle assumptions and supplied-key fixtures explicit. Positions zero-based,
header-inclusive, half-open. Freeze before suffixprediction; ledger and verify.
