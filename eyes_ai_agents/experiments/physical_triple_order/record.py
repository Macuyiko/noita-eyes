import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_text());a=json.loads((HERE/'audit.json').read_text());p=json.loads((HERE/'preflight.json').read_text())
    assert r['complete'] and not r['invalid'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    table='\n'.join(f"|{x['name']}|{x['status']}|{x['seconds']:.3f}|{x['native_attempts']}|{x['search_decisions']}|{x['search_conflicts']}|" for x in a['phases'])
    first=next(t for t in r['phases'][0]['trace'] if 'variables' in t)
    text=f'''# N734: exact full physical Boolean model remains unresolved

**No full actual or unknown-control key found. No model/family exclusion.**

This test closes the gap exposed by N733: fit actual ordered head histories,
not just a chart admitting partial triple maps. Every one of1036actual cells
has the stable-extraction pair-order recurrence and a legal80command constraint.
At each of the retained word entries, the SAME relative card action must carry
the actual complete head order into the aligned head. Induction along mapped
targets then forces genuinely equal position-triple input words.

Retain only the explicit hypotheses0/2/3: E2[40:71)~[75:106),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50). Word1(E4–E5) is not imposed;
its deletion is a hypothesis, not a historical conclusion. Shared initial
tile/blank board on84three-subsets, stable extraction, common initial head.
Initial head is a free root012-preserving permutation. Canonical stutter action
uses all nine actual cases and each control's own214cases. No old chart-column
gauge, language/alphabet cap, plaintext crib or supplied-chart hint.

## Full move encoding

Pair order after selecting a target triple is set by differing membership;
equal membership retains previous order. Initial pair order comes from one
true one-hot initial head, ensuring transitivity and a common reset. Every
panel, every first symbol and every suffix is modelled.

Let B be the old front/blank triple. A legal80move changes the order of some
pair inside B or inside its six-card complement. Otherwise selected cards form
a prefix in each block, giving exactly the forbidden positions012,013,034,345.
One witness Boolean per card pair implies same Bmembership and changed order;
an OR of36witnesses enforces legality at every step. No83move relaxation accepted.
There are no lazy chart cuts or after-evaluation move-rule changes.

Actual CNF: {first['variables']}variables/{first['clauses']}clauses. Known source
CNFs97059vars/501683and502007clauses. No time-indexed permutation elements;
the physical state is represented by Boolean card-pair order.

## Bounded unknown fits

|Dataset|Verdict|Phase seconds|Native search calls|Decisions|Conflicts|
|---|---|---:|---:|---:|---:|
{table}

Max16parallel Glucose4case processes on24logical processors/128GiBmemory,
fresh2/8/32/128s rounds with180s total per dataset, no hints. Actual9cases and
source214cases reflect their different admitted stutter information; no timing
significance or recovery-quality comparison is inferred. Source1has55terminal
UNSAT cases but159unresolved; its true case is not excluded. None of the nine
actual cases resolved. Decisions include restarted/repeated search and are not
counts of distinct keys or independent experiments.

Separate construction/bootstrap/search seconds and native stats are retained
per attempt, so these results cannot be mistaken for presolve-only timeouts.
Whole driver {r['seconds']:.3f}s. Native driver and independent auditor exit0.
Failure on known-compatible sources prevents an exclusion from these budgets.
Do not escalate unchanged runtime/rounds on this formulation.

## Validation and limits

The local order-update/witness truth tables (16/32rows) and15780head/target
cases pass.128fixed-chart n5fixtures agree with exhaustive12headframes:
65SAT/63UNSAT. Independent auditor checks an additional128unknown-action entry
fixtures, including a tautological second word to exercise conditional entry
mapping. Both complete true source keys satisfy every physical clause and
recover their known1036commands; supplied key feasibility is NOT unknown-key
recovery. N733's old actual chart is independently rejected even with legality
relaxed, confirming that the entry constraints close its specific loophole.

Independent formula-indexed regeneration agrees on every tiny/full supplied/SAT
formula and the first/last attempted unknown formula of each dataset. Other
UNKNOWN attempts have hash/stats metadata checked, not a claim that all their
full formulas were separately regenerated. Any acceptedSAT would additionally
need every-clause and all1036literal forward/decode/inverse checks plus exact
retained words and normalization. NoSAT occurred, so no such key is claimed.

Sole corpus data/corpus.json all1036 retained, no masked fixture replacement.
Raw0based/header-inclusive/half-open. All inputs/chart/data exposed; no blind
prediction, statistical confidence, message, language or historical claim.
Exact input/model/code/key/log hashes in result.json/preflight.json/attempts.
ResultSHA256 `{a['result_sha256']}`;
auditor `{a['auditor_sha256']}`;
independent regenerator `{a['independent_regenerator_sha256']}`.
Read PLAN.md. No old workspace executable dependency; small current helper
code copied locally or imported with explicit hash binding. Baseline verifies.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig'))))
    if 'N734' not in {x['id'] for x in rows}:
        scope='ExactFULL1036Boolean relativeheadorders/entrycovariance/80movelegality underexplicit0/2/3policy. Actual97059vars'+str(first['clauses'])+'clauses all9casesUNKNOWN179.525s; N718sources214casesUNKNOWN180.629/181.065, source1only55UNSATpartial.16caseprocesses2/8/32/128nominal180perdataset no hints. Native decisions100048056/700918620/462356278, notpresolve-only/nodistinctkeycount.128fixed65SAT63UNSAT+128unknownentryoracles+2fulltrueclause keys+oldchartentrynegative independentPASS. First/last unknownCFsamples rebuilt, notallunknowns. Noactual/controlunknownkey/exclusion/PT. ResultSHA256='+a['result_sha256']
        stream=io.StringIO(newline='');csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerow(['N734','Exact full physical Boolean pair-order moving-triple recovery','OBSERVED',scope,'experiments/physical_triple_order/RESULTS.md','Different identifying information or substantially different inference/construction; stop unchanged nine-card solver/budget variants after failed unknown-positive feasibility. Not UNKNOWN/nativecase rejects as familyexclusion or physical compat as historicalkey.'])
        with ledger.open('a',encoding='utf-8',newline='') as f:f.write(stream.getvalue())
    manifest=ROOT/'SHA256SUMS.txt';content=manifest.read_text();content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',sha(ledger),content);assert count==1
    manifest.write_text(content,encoding='utf-8',newline='\n');print('N734',a['result_sha256'])


if __name__=='__main__':main()
