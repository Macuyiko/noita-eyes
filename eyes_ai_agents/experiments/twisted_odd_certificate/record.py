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
    assert r['complete'] and a['status']=='PASS' and a['certified'] and a['result_sha256']==sha(HERE/'result.json')
    checks={x['name']:x for x in r['checks']};table=[]
    for x in r['actual']:
        ch=checks[x['name']];assert ch['verified'];kind='3-cycle' if x['last']==[0,1,2,3,4,5,7,8,6] else '5-cycle'
        table.append(f"|{x['name']}|{x['signs']}|{kind}|{x['native_seconds']:.3f}|{x['proof_lines']}|{ch['seconds']:.3f}|VERIFIED|")
    text='''# N744: independently certified odd-E2 twisted-chart exclusion

**All eight cases have independently accepted UNSATcertificates.** There is no
68-label injected chart into ordered off-diagonal pairs of9cards, acted on by
the parity-coupled S9action, satisfying all four selected input-word hypotheses
with an odd E2relative action. No actual key, plaintext or language recovered.

## Exact scope and physical consequence

Action phi_p(a,b)=(p(a),p(b))if p even and(p(b),p(a))if p odd. Same four
hypothetical common-input words, full1036sole corpus, raw0based/header-inclusive/
half-open E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
These input identities are hypotheses, not ciphertext observations or a crib.
The68-label component must embed in the72off-diagonal objects; diagonal9and
auxiliary2cannot contain it. The8fixed stutter symbols/noninvolutive chain imply
an even stutter with type1^6+3 or1^4+5. Card-conjugacy and global coordinate-
reversal gauges are sound and complete. No fixed physical head is also imposed.

N741proves that the specific N740prototype produces an ODD E2relative action:
all35intervening cells are normal, and each normal command is odd. Therefore
that update/readout recipe cannot satisfy these four input identities. This
consequence also holds with different panel initial decks or an external first
symbol: the35-step E2argument is inside one panel. The same output chart and
the documented transition/readout semantics remain necessary premises.

N743constructively equates N742's complete-chart/prefix-parity problem to this
smaller target, so its earlier native rejection now has an independent
certificate. Historical N742receipts remain unchanged. This is not an exclusion
of the parity-coupled READOUTalone: a hypothetical compatible readout chart
would have to give E2an EVENrelative permutation. Its existence is not proved.
Other update rules, carriers, equality policies or general GAK/XGAKremain open.
No particular passage assumption has been identified as false.

## Exhaustive case cover and proof outcomes

Only p0odd is fixed. Signs of p1/p2are arbitrary and each of the two complete
stutter types is tested:8cases. Every case1680variables/194194clauses.

|Case|First3sign bits|Stutter|Native seconds|Proof lines|Check seconds|Result|
|---|---|---|---:|---:|---:|---|
'''+ '\n'.join(table)+f'''

Glucose4via PySAT1.9.dev22,8independent single-threaded proof producers in
parallel, each180s/900000conflicts. These are eight logical cases, not a
single-worker CP-SATrecovery run. No case reached either cap. Native stats,
construction/bootstrap timings and exact CNF/metadata/model/proof hashes saved.
Total proof lines{sum(x['proof_lines'] for x in r['actual'])};whole driver
{r['seconds']:.3f}s. No additional seeds/backends or larger-time retry.

Each certificate is checked against its exact original CNFby frozen upstream
drat-trim Cchecker,<=300s/2million lines, at most4parallel checks. All exit0with
`s VERIFIED`. Acceptance is external to the producer, not inferred from native
UNSAT. No checker timeout/rejection is counted as exclusion. A false empty proof
on a known satisfiable formula is rejected. No redundant full proof replay is
claimed by the final receipt audit.

## Calibration and independent semantic audit

Sixteen n3fixtures exhaust720charts each, counts
`{a['tiny_oracle_counts']}`;8SAT/8UNSAT. All8tiny UNSATproofs independently
verify. Eight fresh compatible n9fixtures744000..7cover every sign/stutter
case, domains26/28/27/11,8fixed stutter+chain. Their known assignments satisfy
every clause after the valid coordinate-swap gauge, and all eight unknown
endpoint fits return SATunder the same180s/conflict cap. These are GEOMETRY/
CNFtests, not full physical/source-language/unknown plaintext recovery.

The independent auditor imports no encoder or solver. It derives all literal
indices and regenerates{a['semantically_regenerated_clauses']}clauses across
32formulas, comparing full canonical clause multisets. XORclauses are generated
from their forbidden truth assignments. It independently checks source truths,
every SATmodel/endpoint action/sign, exhaustive tiny oracles, full raw main
component/maps, actual E2gap, complete stutter classification and all8case
bindings. Every accepted proof/CNF/checker/log hash is bound to those audited
formulas. Certificate checking itself was performed by the independent Cbinary.

Everything is retrospective: actual data/native status and prior model results
already exposed. No blind prediction, p-value, language identification, key
count or claim that these hypotheses are the historical plaintext. No mutation
of old failures into successes: this is a new independent encoding/proof of
the exact N743reduced necessary scope. No changes after evaluation.

## What this tells construction work

Under this readout and all four identities, E2's relative action cannot be odd.
The specific all-normal-commands-odd prototype is now closed conditionally.
With common reset AND diagonal/auxiliary commands even, a surviving version
would need both even and odd normal updates: all-even updates reduce to the
ordinary-action N739exclusion; all-odd normal updates fail this certificate.
This is a requirement for a separately specified future construction, not
permission to alter this failed recipe and call the original successful.

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Each case's exact CNF/proof/checker-log hashes are in result.json/check receipts.
Baseline verification establishes consistency, not a solved puzzle.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N744' for x in rows):
        scope=(f"CERTIFIED all8cases: N743main68twistedS9ordered9pairs+oddE2 under4wordhypotheses UNSAT. Signs[1,a,b]xstutter3/5,1680vars194194clauses each. 8g4producers180s/900kconflicts allUNSAT1.98..23.15s; all8independentCcertificates VERIFIED2.96..44.20s. "
               f"16all720chartoracles8checkedUNSAT+8freshcasepositiveSAT/truths;{a['semantically_regenerated_clauses']}independentclauses/raw/sign/gauge/case/hashauditPASS. ClosesN742necessaryscope andN740all-normal-odd prototype evenwithfreeIV/externalfirst undersamechart/hypotheses; NOTreadout-alone/generalXGAK/PT exclusion. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N744','Certified eight-case odd-E2 parity-twisted exclusion','OBSERVED',scope,'experiments/twisted_odd_certificate/RESULTS.md','Different justified update/readout/carrier or equality policy; no same certified search, all-odd failure as mixed-parity/readout-alone exclusion, changed recipe as original success, or inferred actual plaintext/alignment identity.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N744 recorded; all eight certificates verified, puzzle unsolved')


if __name__=='__main__':main()
