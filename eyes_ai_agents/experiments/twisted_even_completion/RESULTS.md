# N745: complete certified exclusion of the parity-twisted nine-card action

**All remaining six cases have independently accepted UNSATcertificates.**
Together with N744and N739, this covers every parity case of N740's action:
phi_p(a,b)=(p(a),p(b))for even p and(p(b),p(a))for odd p. Under the four
selected common-input/relative-action hypotheses, no compatible nine-card
ordered-pair chart exists. No plaintext, language or historical key recovered.

This closes the READOUTACTIONMODEL, not merely N740's all-normal-odd update
prototype. Mixed-parity shuffles do not rescue this same action under these
hypotheses. Different initial decks or an external first symbol do not change
this necessary relative-action problem. State-dependent dynamics that do not
induce one constant relative card permutation per aligned passage, different
carriers/actions or changed input-identity hypotheses are outside the result.
No observed ciphertext isomorph is invalidated or identified as false plaintext.

## Exact complete case split

The68-label connected component must lie in72off-diagonal ordered9-card pairs:
diagonal9and extras2cannot contain it. Stutter8fixed labels and a distinct
3-label chain force an even noninvolutive card permutation with>=4fixed cards,
hence only1^6+3 and1^4+5. Card conjugacy and global coordinate-reversal gauges
remain valid. No initial physical head is also fixed.

* p0odd, p1/p2arbitrary:8cases independently certified in N744.
* p0/p1/p2all even:phi equals the ordinary coordinatewise action; N739's
  certified larger ordinary formula excludes these2stutter cases as a subset.
* p0even, at least one of p1/p2odd:the6cases below, all now certified.

These disjoint regions exhaust8parity profiles x2stutter types=16cases. There
are14case-specific new proofs across N744/N745plus the earlier ordinary proof
covering the all-even subset, not16independent new observations or signals.

All use the SAME four hypothetical equal-input windows and same full1036sole
corpus, raw0based/header-inclusive/half-open:
E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
The full actual data are retained; explicit68-component necessary reduction
does not replace or truncate the corpus. The result assumes their induced
relative-action equations, not merely visual equality of ciphertext patterns.

## New native cases and independent certificates

|Case|First3sign bits|Stutter|Native seconds|Proof lines|Check seconds|Result|
|---|---|---|---:|---:|---:|---|
|actual0|[0, 0, 1]|3-cycle|23.762|976935|40.560|VERIFIED|
|actual1|[0, 0, 1]|5-cycle|1.877|162318|2.928|VERIFIED|
|actual2|[0, 1, 0]|3-cycle|21.185|805211|35.856|VERIFIED|
|actual3|[0, 1, 0]|5-cycle|1.982|165210|3.116|VERIFIED|
|actual4|[0, 1, 1]|3-cycle|19.935|802129|33.717|VERIFIED|
|actual5|[0, 1, 1]|5-cycle|2.051|175398|3.318|VERIFIED|

Byte-identical N744CNFencoder and native engine; only the previously untested
case signs and fresh sources changed. Each case1680variables/194194clauses.
Glucose4/PySAT1.9.dev22,180s/900000conflicts each, no hints/retries. Six active
logical cases run in parallel using the frozen engine's pool of up to8workers;
this is not a single-worker CP-SATrecovery run. All terminate below both caps.
Native stats and construction/bootstrap/search timings are saved.

Each exact certificate is accepted by the same independent upstream drat-trim
Cchecker,<=300s/2million lines, at most4parallel checks. Every checker exits0
with`s VERIFIED`. Native status alone is not counted as proof. Total new proof
lines3087201; whole driver70.121s.
No actual SATwitness or full relative-chart extension was generated.

## Calibration and audit

Sixteen n3fixtures enumerate all720charts each, with even first action and a
fixed even stutter; counts`[36, 18, 36, 18, 36, 18, 720, 18, 0, 0, 0, 0, 0, 0, 0, 0]`. Eight SAT/eight UNSAT,
all eight tiny proofs independently accepted. Six fresh compatible n9fixtures
745000..5cover all new cases, domains26/28/27/11with8fixed stutter+chain. All
known assignments satisfy the complete formula and all six unknown endpoint
fits return SATunder the same180s/conflict cap. These are CNF/representation
calibrations, not full physical-key or language recovery, and not a null model.

Independent N744formula-indexed auditor is hash-frozen and reused only as an
audit helper. It regenerates2336160clauses across
28new formulas and compares full canonical clause multisets. The audit checks
all known truths, every SATmodel/action/sign, exhaustive tiny oracles, exact
raw mapped data and case bindings. It verifies that the prior certified odd
cases and ordinary model use the SAME68labels and raw map equations, that the
two stutter cases are covered, and that the16-case union has no gap. Every
proof/CNF/metadata/checker/log hash is bound to those independently regenerated
formulas. No redundant full certificate replay beyond the reported independent
Cchecks is claimed. Prior certificates remain unchanged and separately bound.

All data/earlier native statuses already exposed; fresh algebraic controls but
no blind prediction/statistical significance/independent-repeat claim. Source
fixtures are not substituted for the actual corpus. No model alteration after
evaluation, selection of a favorable language, or failed timeout rebranded as
exclusion. No particular input-equality assumption has been proved false.

## Implication for the search

The previous suggestion that mixed normal shuffle parities might rescue this
readout was a remaining possibility after N744; these new cases now close that
possibility under the same four hypotheses. N740's broader action model is
conditionally excluded. This does not exclude all nine-card ciphers, all
perfectly isomorphic mechanisms, other parity lifts, general GAK/XGAKor other
equality policies. Further work needs a different justified representation or
independent reason to revise those hypotheses, not more time on these certified
cases or a renamed version of the same readout.

ResultSHA256 `12497353325c556a9345155120c621979c94c3a6ae924e1d9764c26da04554ef`.
AuditorSHA256 `56dbab78aab391b0b0dcccd4313b16169ca7150f24c55dc42a5a8edcfb86b21a`.
Independent formula helperSHA256 `ec0b3cd34ec64b0f6cdb9231ac228a428d6b34012e11ce1f4d7cc9d5afab3b8c`.
Exact data/code/prior-certificate/model/CNF/proof/checker/log hashes retained.
Baseline verification checks consistency, not a solved Eyes message.
