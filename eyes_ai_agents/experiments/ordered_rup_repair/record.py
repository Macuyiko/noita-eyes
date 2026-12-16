import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());c=json.loads((HERE/'native_check.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json') and a['native_check_sha256']==sha(HERE/'native_check.json')
    x=r['actual'];v=x.get('verification',{});cert=a['certified'];assert cert==(r['certified'] or c['verified'])
    title='repaired conditional ordered-pair exclusion certificate' if cert else 'ordered-pair certificate remains unresolved'
    verdict=('The frozen nine-card ordered-pair representation is independently excluded under the four stated repeated-input hypotheses.' if cert else 'No independently accepted full certificate; the conditional model remains uncertified.')
    text=f'''# N739: {title}

{verdict}
No plaintext, language, historical mechanism or general GAK/XGAK exclusion.

## Exact unchanged scope

N692/N693/N694same68-main-label injection into72off-diagonal ORDERED pairs of
nine hidden cards. The four relative maps act by one permutation on both card
coordinates, under hypothetical identical input words E2[40:71)~[75:106),
E4[58:90)~E5[59:91),E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
All1036sole corpus cells underlie the maps; map domains26/28/27/11retain only
the forced main68component. Other labels are not silently substituted into a
different benchmark. Coordinates raw0based/header-inclusive/half-open.

The complete canonical stutter types are1^6+3,1^5+4,1^4+2+3,1^4+5; the same
global coordinate-swap gauge as N692is retained. No new physical recipe, initial
head, alphabet/language assumption or additional alignment is introduced here.
An exclusion says this representation and all four word hypotheses cannot
jointly hold. It does not identify which word assumption is false or reject
unordered13-card pairs,9-card triples,other carriers or general deck ciphers.

## Concrete repair and results

N693's old ORToolsDRATproof remains rejected. N739uses a different proof producer,
Glucose4(g4),whose later N727/N728pipeline had been calibrated, on the EXACT
frozen1471variable/185624clause CNF. No extra solver seeds/backends or changed
clauses selected after evaluation. Native full status{x['status']} in
{x['native_seconds']:.3f}s, stats `{x['stats']}`. Proof lines{x.get('proof_lines',0)}.

* Independent watched-literal RUPchecker: `{v.get('status','UNRUN')}`,
  {v.get('seconds',0):.3f}s. Deletions are ignored soundly by retaining proved
  clauses. No RUPacceptance inferred from a native solver verdict.
* Separate upstream native drat-trim checker: `{c['status']}`,
  {c['native_seconds']:.3f}s, exit{c['exit_code']}. DRATacceptance establishes
  UNSAT without claiming this checker separately labels every step as RUP.

The additional native checker was specified before its outcome in
ADDITIONAL_CHECK.md while the RUPcheck was running; same proof/formula,300s,
no new search. Both outcomes retained. A false empty proof on a satisfiable
formula is rejected. Native solver cap180s, RUPchecker cap300s/2million lines,
native checker cap300s. The proof backend is one single-threaded g4instance;
this is certificate production, not a CP-SATrecovery run. N694's separate
16thread CMSnative rejection remains an independent previous result.

## Calibration and audit

All8small fixtures agree with the exhaustive historical oracle:4SAT/4UNSAT;
all4new tiny proofs independently pass. Both full EXPOSEDpositive CNFs return
SAT, every model clause and ordered endpoint map replays. SATcalibration runs
without proof mode to avoid N693's SATproof-shutdown defect; no failed process
is called successful. New driver exits normally. One checker import-cache
setup error was fixed before any native calibration, with no formula change.

The frozen N693independent semantic auditor regenerates all11formulas,
checking{a['checked_clauses']}clauses, metadata/canonical types/indices. The new
audit replays every SATmodel and small proof, binds the large proof/artifact/
checker-log hashes, and re-derives every actual map from data/corpus.json.
It does NOT claim an extra redundant full proof replay beyond the two reported
independent checkers. Large-check receipts and full logs remain available.

Timing deviation: PLANasked raw-map rederivation before native search. The
driver regenerated CNFsemantics first; a separate raw-map comparison was then
performed DURING the native run and repeated by the final auditor. It agrees
exactly. No map/clauses/selection changed based on the result. All inputs,
native rejection and controls already exposed; no blind discovery/prediction,
statistical comparison or unknown-key recovery claim.

CNFSHA256 `{x['cnf_sha256']}`.
New proof gzipSHA256 `{x.get('proof_sha256','none')}`.
ResultSHA256 `{a['result_sha256']}`.
Native-checkSHA256 `{a['native_check_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Exact code/checker/source/model/proof/log hashes retained in JSON receipts.

Binary-packing rereview during this turn found no unresolved payload field:
N373/N379already cover canonical inversion and the discarded low digit. No
storage or language fit was rerun. Public repository/wiki browsing supplied no
new parameter or input used in this certificate experiment.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(z['id']=='N739' for z in rows):
        scope=(f"ExactfrozenN6931471var185624clause ordered9card68into72offdiag/fourtrimmedwordhypotheses,NOTnewfamily/history/PT. Newg4proofnative{x['status']}{x['native_seconds']:.3f}s/{x.get('proof_lines',0)}lines, RUP{v.get('status')}, independentC{c['status']}, certified{cert}. "
               f"8tiny4SAT4checkedUNSAT+2fullpositiveSAT/models/endpointsPASS;11formulas{a['checked_clauses']}independentsemanticclauses/rawfull1036maps/hash/logauditPASS. Actualrawcheckduringnotbeforenative disclosed. No solver/model retries/newkey/PT/generalGAKexclusion. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N739','Repair frozen ordered-pair infeasibility certificate','OBSERVED' if cert else 'UNRESOLVED',scope,'experiments/ordered_rup_repair/RESULTS.md','Distinct representation or independently justified equality-policy change; no unchanged certified native search, inferred false alignment, or conditional chart rejection as general XGAK/plaintext exclusion.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N739 recorded, certificate accepted:',cert)


if __name__=='__main__':main()
