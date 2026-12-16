# N161: ordering-free interpanel phase-coincidence recovery

Frozen before generating new sources or evaluating coincidence profiles.
Model hypothesis: c_m[t]=C[(p_m[t]+beta_m+t)%83], arbitrary shared ordering C,
shared arbitrary input supportS<=37, beta0=0, first symbol ordinary. N159's joint
support/order descent failed; this is a different, ordering-free statistic.
If clocks align t+beta_m=u+beta_n, equal ciphertext means equal source code,
independently of C. Candidate offset differences may therefore enrich matching
symbols, but this is a proposed surrogate, not an established likelihood theorem.

For each pair m<n and delta=(u-t)mod83, count opportunities N_mn[delta] and
equal-symbol hits H_mn[delta]. Frozen integer weight83*H-N (center1/83) and
objective sum_m<n weight_mn[(beta_m-beta_n)mod83]. No scanning other contrasts,
lags, weights, source alphabets or normalizations after evaluation. Finite lengths
make N unequal; explicitly subtract N. Raw labels enter only via equality, so
global raw renaming is an EXACT invariant, not an independent negative/pvalue.
No score significance or model exclusion follows without appropriate controls.

Fresh full1036 sources seeds161001..161004/K26,37,26,37 using exact N153 generator
(uniform support codes except choices repeating last raw output), fourconjugates
seeds161100..161103. Generate all8 beforefit/no retry/coverage conditioning.
Shapes solelydata/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Worker only n83 and688prefix raw cells/[0:floor(2*n/3)) perpanel, fitseed161,
restarts64/sweeps16. No q/S/source seed/codes/truebeta/suffix348 in workerinput.
All actual target data previously exposed; no actualfit or untouched holdout.

Fit budget: restart0betaall0; remaining63 uniform random beta1..8, beta0=0.
Each of16sweeps scans lexicographic ALL28unordered pairs of nonanchor panels.
For each pair enumerate83^2 phase pairs, all othersfixed, choose highest exact
objective; keep current pair on ties, else first row-major pair. No earlyfixed-
point exit. Save every chosen move including before/after pair, objective and
hash of full6889-value grid. Prefix-selected final beta by(maxscore,lexbeta),
no suffix selection. 28672 blocks/197521408 grid cells perfit.600s safety
betweenblocks only; UNKNOWN not exclusion.
First original+conjugate both complete. Gate EXACT all8nonanchor true offsets;
if eitherfails remaining6UNRUN and actualfits0. Even if all8pass, separate frozen
protocol required before actualuse. This is only phase recovery, not q/S/key.

Preflight16 n5/3panel cases: each pairgrid versus literal complete enumeration
and supplied-key complete-period constant-code examples with unique truephase
global optimum. Independent checker noNumPy/fitter: positional hit enumeration,
allinput/constants/RNG/sourcephysicalwheel replay, every saved local pairgrid
and choice (compressed with identical-state proof when repeated), final selection,
three damaged actual weight/key/grid artifacts. Compute known truephase score
ONLYafterfitsfreeze. If selectedwrongscore>truthscore, this is a directly checked
counterexample to truth maximizing this surrogate, regardless of optimizerglobal
optimality. Tie/UNKNOWN weaker; no family exclusion. Suffix scores descriptive
under frozen phases, no suffixoptimization. Input/source/key/code hashes retained.
Corpuscoords zero-based/header-inclusive/half-open. Ledger afterward and verify.
