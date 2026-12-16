# N164: blind Fourier-SVD initialization of ordering and panel phases

Frozen before fresh generation/fits. Model hypothesis unchanged:
c_m[t]=C[(p_m[t]+beta_m+t)%83], arbitrary shared q=C^-1/supportS<=37,
q0=beta0=0, all first symbols ordinary. No established cipher/language/meaning.
N163's supplied-phase partial success is NOT blind calibration. Here workers
receive NO true phases or other key material. New joint initialization:
for each k1..41 build Z[m,c]=sum_{t:raw_m[t]=c} exp(2*pi*i*k*t/83).
Under an ideal uniform common-code sampling assumption Z can approximately
factor as commoncoefficient*exp(-ik beta_m)*exp(ik q(c)). Finite windows/carrier
rejection violate that simple expectation; this is an unproved heuristic.

For EACH mode retain full numerical SVD U,s,Vh (singulars descending). Derive
beta_m=round(-arg(U_m0/conjugate-phase reference U_00)*83/(2pi))*inverse(k)
mod83, using U_m0*conj(U_00) for relativephase. If abs(U_00)<=1e-12 use all0.
For q sort top Vh row phases quantized to1e-12turns, abs<=1e-12=>bin0;
(bin,rawlabel) ties, rank*inverse(k), subtract q(0). No mode/sign/threshold scan.
All41 SVD initial q,beta pairs retained. Equal-budget random arm41 q/beta
pairs from RNG164, anchors0, sharedpool across allK. No oracle phase arm.

Both arms allK1..37,32sweeps perinitial. InitialS topK prefixcode histogram,
ties numeric. Sweep exact whole-q assignment given beta,S; then exact independent
panel-phase scan83values given q,S; then topKsupport. Preserve current q/phase/
membership on equal objective where N151 helpers specify, otherwise numeric.
No early fixedpoint stop. 48544assignments/arm97088/worker;776704 phaseblocks
and64466432 phase candidates/worker.600s safetybetweenstarts; UNKNOWN not exclusion.
After EACH profile ends remove only S members unused by decodedprefix, preserve
errors/q/beta, and select by(errors,effectiveK,q,beta,S). Same canonical rule N163,
not post-evaluation modification. No extra support/phase neighborhoods or retries.

Fresh full1036 sources164001..164004/K26,37,26,37; conjugates164100..164103;
unchanged N153 generator with explicit previous-output rejecting carrier choices.
All8 beforefit/no conditioning/retries. Worker onlyn83/cap37/688prefix/seed164/
sweeps32/seconds600, NO beta/q/S/trueK/source seed/codes/suffix348. Source shape
soledata/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All actual data previously exposed; no untouched target holdout.

Both first original+conjugate freeze/finish BEFORE any truth or suffix comparison.
Independent checker evaluates exact q+beta+S and all348 suffixcodes; BOTH SVD
cases mustpass else remaining6UNRUN/actual0. Ifpass continuepairs in order under
samegate; actualfit requires separateprotocol even allpass. Random arm diagnostic
cannot change gate. Globalrenaming equivalent/notindependentnegative/pvalue.
Whole blind key recovery here still only synthetic code indices, not language.

Preflight32existing n5 scalar-block fixtures plus12new n7 complete-period
constant-code plants with threepanels: all3modes must recover q+beta exactly.
Independent checker noNumPy/fitter: direct occurrence complex matrix; full SVD
reconstruction/orthonormality/singularvalue order within1e-8; phase/rank derivation;
random starts; all saved profiles/lastqassignment duals/phase minima/support/
canonicalselection; native earlier sweeps not all independently certified.
Regenerate all sources/RNG and physical wheels. Three damaged actual factor/
phase-cost/input artifacts rejected. Exact input/key/helper/code hashes retained.
No global optimum or family exclusion from recovery failure. Corpuscoordinates
zero-based/header-inclusive/half-open; ledger afterward and verify.
