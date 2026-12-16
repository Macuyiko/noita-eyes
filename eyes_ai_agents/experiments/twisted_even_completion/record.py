import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['whole_twisted_readout_certified'] and a['result_sha256']==sha(HERE/'result.json')
    checks={c['name']:c for c in r['checks']};table=[]
    for f in r['actual']:
        ch=checks[f['name']];assert ch['verified'];kind='3-cycle' if f['last']==[0,1,2,3,4,5,7,8,6] else '5-cycle'
        table.append(f"|{f['name']}|{f['signs']}|{kind}|{f['native_seconds']:.3f}|{f['proof_lines']}|{ch['seconds']:.3f}|VERIFIED|")
    text='''# N745: complete certified exclusion of the parity-twisted nine-card action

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
'''+ '\n'.join(table)+f'''

Byte-identical N744CNFencoder and native engine; only the previously untested
case signs and fresh sources changed. Each case1680variables/194194clauses.
Glucose4/PySAT1.9.dev22,180s/900000conflicts each, no hints/retries. Six active
logical cases run in parallel using the frozen engine's pool of up to8workers;
this is not a single-worker CP-SATrecovery run. All terminate below both caps.
Native stats and construction/bootstrap/search timings are saved.

Each exact certificate is accepted by the same independent upstream drat-trim
Cchecker,<=300s/2million lines, at most4parallel checks. Every checker exits0
with`s VERIFIED`. Native status alone is not counted as proof. Total new proof
lines{sum(x['proof_lines'] for x in r['actual'])}; whole driver{r['seconds']:.3f}s.
No actual SATwitness or full relative-chart extension was generated.

## Calibration and audit

Sixteen n3fixtures enumerate all720charts each, with even first action and a
fixed even stutter; counts`{a['tiny_oracle_counts']}`. Eight SAT/eight UNSAT,
all eight tiny proofs independently accepted. Six fresh compatible n9fixtures
745000..5cover all new cases, domains26/28/27/11with8fixed stutter+chain. All
known assignments satisfy the complete formula and all six unknown endpoint
fits return SATunder the same180s/conflict cap. These are CNF/representation
calibrations, not full physical-key or language recovery, and not a null model.

Independent N744formula-indexed auditor is hash-frozen and reused only as an
audit helper. It regenerates{a['semantically_regenerated_clauses']}clauses across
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

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Independent formula helperSHA256 `{a['formula_auditor_sha256']}`.
Exact data/code/prior-certificate/model/CNF/proof/checker/log hashes retained.
Baseline verification checks consistency, not a solved Eyes message.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N745' for x in rows):
        scope=(f"CERTIFIED remaining6evenE2/non-all-even parity profiles xstutter3/5 ofS9phi ordered-pair action. All6g4UNSAT1.88..23.77s/1680vars194194clauses; independentCproofsVERIFIED2.93..40.57s;180s900kconflictmatchedbudgets. CombinedN7448+N739all-even subset exhaust16cases=>N740READOUTconditionallyexcluded under SAME4word/relative-action hypotheses, notjustall-oddprototype. "
               f"16all720oracles8checkedUNSAT+6freshcasepositiveSAT/truths;{a['semantically_regenerated_clauses']}independentclauses/raw/caseunion/priorproof/hash auditPASS. Noactualchart/physicalkey/PT/generalXGAKexclusion. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N745','Certified completion of parity-twisted ordered-pair cases','OBSERVED',scope,'experiments/twisted_even_completion/RESULTS.md','Different justified action/carrier or independently motivated equality policy; no same certified cases/time retries, mixed-parity update as rescue of this readout, geometry/case proofs as plaintext, or general nine-card/XGAK exclusion.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N745 recorded; whole parity-twisted action conditionally excluded, puzzle unsolved')


if __name__=='__main__':main()
