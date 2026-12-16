import csv
import hashlib
import io
import json
from pathlib import Path
import re
from collections import Counter

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    table='\n'.join(f"|{x['name']}|{x['status']}|{x['seconds']:.3f}|{x['native_seconds']:.3f}|{y['candidate_count']}|{x['cuts']}|" for x,y in zip(r['phases'],a['phases']))
    phase=r['phases'][0];candidates=[json.loads(line) for line in (HERE/'source0.candidates.jsonl').read_text().splitlines()]
    lengths=Counter();first=Counter()
    for c in candidates:
        for x in c['proofs']:
            lengths[len(x['clause'])]+=1
            if x['proof']['kind']=='prefix' and x['proof']['panel']==0:first[x['proof']['end']]+=1
    early=sum(v for k,v in first.items() if k<=6)
    assert early==659
    smallcounts=[x['feasible_charts'] for x in p['tiny']]
    text=f'''# N737: exact pair geometry recovered; physical keys still unresolved

No complete physical key, actual fit, plaintext, language or mechanism exclusion.
Stop: {r['stop']}. Actual unrun: {r['actual_unrun']}.

This tests the SAME N735recipe, not a new family: common initial13card head,
two variable nonpivot read positions, emit unordered pair then0<-low<-high<-0,
five static auxiliaries. Chart unknown, no alphabet cap, language model or crib.
All1036sole corpus cells including first symbols. Four input-equality hypotheses
at raw0based/header-inclusive/half-open coordinates E2[40:71)~[75:106),
E4[58:90)~E5[59:91),E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
No equalities are called ciphertext facts.

## Different inference, frozen recovery gate

Direct one-hot bijective83-label complete pair chart, membership bits and four
inducing S13permutations ensure exact geometry. This is not N688's approximate
line-graph relaxation. Identity physical initial head fixes card names; sorted
auxiliary columns remove only5! nuisance names. No additional chart anchor.

Local forced-normal star obstruction sets are closed under all partial maps
and inverses before fitting. On source0:52seeds,53closure sets,39minimal sets.
Literal full physical replay rejects candidates and adds chart-prefix clauses
to one persistent CryptoMiniSat solver with16native threads. Generalized
membership/auxiliary star/double cuts are also implemented. Any accepted key
must pass all panels and every actual decoded-input equality.

|Dataset|Status|Phase seconds|Native seconds|Complete geometry candidates|Cuts|
|---|---|---:|---:|---:|---:|
{table}

Source0base23587variables/112580clauses; construction{phase['construction_seconds']:.3f}s,
bootstrap{phase['bootstrap_seconds']:.3f}s,671native calls,670SATmodels. All6029
full-size cuts are physical PREFIX cuts. No full-size star/double/word cut was
generated; the generalized machinery is exercised by tiny fixtures only.
Do not attribute candidate speed to star closure or cut type without a paired
ablation. No distinct-key-space size or independent-replication count inferred.

Unknown-positive recovery fails under180s/16threads/default native settings,
no hints/retries. Source1and actual are unrun. This is no construction exclusion.
The Python CryptoMiniSat API exposes solve results/timing here, not CP-SAT
presolve/branch counters; no invented phase diagnostics. SATreturns establish
that native solving produced models. Native UNSATtiny verdicts have exhaustive
oracle backing; no large independently checked UNSATcertificate is claimed.

## What the counterexamples show

E1first-failure distribution (raw indices): `{dict(sorted(first.items()))}`.
{early}/670fail by raw index6. Some candidates reach farther in individual
panels, but none passes the full history. The program counts chart-prefix
no-goods, not eliminating whole equivalence classes of bad state histories.
This identifies inadequate physical-prefix propagation as the obstacle to
address; another unchanged runtime/seed retry has no demonstrated payoff.
NEXT.md describes a prospective exact prefix-circuit method, not a performed
experiment or promised recovery.

## Independent checks

Twelve n4fixtures enumerate all5040charts each, valid-chart counts
`{smallcounts}`. All native SAT/UNSAT outcomes match the independent oracle.
All127tiny lazy cuts retain EVERY valid chart:118prefix,3star,2double,4word.
No type-count claim is used as a full-size recovery result.

The independent auditor imports no producer. It uses inverse positions and
formula-indexed SATvariables to reconstruct every cut, verify its counterexample,
and check every saved native model against every base/previous-cut clause.
It directly replays the four inducing permutations on every candidate chart,
rebuilds star closure, checks source0's full supplied-key assignment and retention
under all6029new cuts, and replays both sources'2072cells forward/decode/inverse with all
four input ties. This validates candidate geometry/cut soundness within scope;
it does not turn a failed recovery gate into a successful key inference.

Fresh sources737000/1use frozen N735recipe/profile generation: all1036shape,
all83outputs/no raw adjacent doubles/nine initial labels/common[66,5]/four input
ties. Source truths are exposed in separate implementation/cut-retention checks,
never supplied as fitting hints. Full stutter profiles are not matched and no
equal-difficulty/significance conclusion is made. Actual data already exposed;
no blind prediction. Calibration means ANY full compatible key, not raw-key
identity or identification of the historical key. No full key was recovered.

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Exact corpus/code/source/key/base-CNF/candidate-model/cut-file hashes saved.
Baseline verifier success verifies the baseline, not decryption.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N737' for x in rows):
        scope=(f"SameN73513cardtwo-read/commonreset/5staticaux/all4wordhypotheses/full1036/noalphabetcap. NewexactonehotpairCNF+4S13actions+starorbitclosure+persistent16threadCryptoMiniSat/literalphysicalcuts. Fresh737000UNKNOWN180.148s671calls670completeGEOMETRYcharts6029PREFIXcuts0fullkeys,source1actualUNRUN. "
               f"23587vars112580clauses52seeds53closure39minimal; native154.620s, noexposedbranch/presolveinvented. E1{early}/670failbyraw6. 12all5040chartoracles+everycutretainsalltinyphysicalkeys+allmodels/priorclauses/directcardactions/2072sourcecodec independentPASS. Noexclusion/PT. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N737','Persistent exact pair geometry plus physical prefix counterexamples','UNRESOLVED',scope,'experiments/pair_lazy_physics/RESULTS.md','Exact physical prefix propagation/circuits with successful unknown-positive recovery or different identifying information; not unchanged prefix-chart no-good/time/seed retries, geometry candidates as keys, or UNKNOWN as exclusion.'])
        path=ROOT/'SHA256SUMS.txt';old=path.read_text(encoding='utf-8')
        new,k=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert k==1
        path.write_text(new,encoding='utf-8')
    print('N737 recorded; no complete key or actual fit')


if __name__=='__main__':main()
