import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    p=json.loads((HERE/'preflight.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    table='\n'.join(f"|{x['name']}|{x['status']}|{x['native_seconds']:.3f}|{x['branches']}|{x['conflicts']}|{'yes' if x['search_started'] else 'no'}|" for x in r['phases'])
    starts='; '.join(' '.join(x['search_start_lines']) for x in r['phases'])
    text=f'''# N735: direct physical two-read pivot inference

No recovered Eyes key, message or language. Actual unrun: {r['actual_unrun']}.
Stop: {r['stop']}.

This is N635's exact thirteen-card prototype, with TWO variable nonpivot read
positions, output their unordered identity pair, then 0<-low<-high<-0. Five
distinct static auxiliary inputs leave the cards unchanged. Common initial
head is identity by card renaming, unknown83-label bijective chart, sorted
auxiliary slot names. No alphabet cap or plaintext crib. All four hypothetical
input-word equalities are imposed at raw0based/header-inclusive/half-open:
E2[40:71)~[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).

N637/N638's common-read-position exclusions do not cover this construction.
The new inference includes every actual card position in every prefix/suffix,
and ties actual decoded position-pair inputs. It does not accept necessary
pair charts, separate free entry states, or a weak isomorphism-only witness.

## Recovery gate

|Dataset|Status|Native seconds|Branches|Conflicts|Reached search|
|---|---|---:|---:|---:|---|
{table}

All full unknown fits use16CP-SAT workers, seed735,180s native limit, no hints.
Native search diagnostics: {starts}
Separate model-construction times, model hashes and complete search logs saved.
CP-SAT branch/conflict totals are its reported counters, not distinct keys or
independent replications. Unknown positives that are not recovered prevent a
timeout-based exclusion. Actual fitting stops behind the frozen source gate.

## Checks

Twelve exhaustive n4 fixtures,5040charts each: oracle valid-chart counts
`{a['small_oracle_chart_counts']}`. All native SAT/UNSAT verdicts agree.
Six generated positive input-word fixtures and six random fixtures; this is an
encoding check, not a ciphertext significance test. Two full supplied-key
checks succeed, native seconds {p['supplied'][0]['native_seconds']:.3f}/
{p['supplied'][1]['native_seconds']:.3f}, and recover all2072known input codes.
Supplying a chart proves feasibility only; it is not unknown recovery.

An independent auditor imports no producer and uses inverse-position transport
to replay all full keys, decode and reverse every move, and check all four
input-word ties. It reproduces every small exhaustive chart count and checks
{a['local_position_cases']}local permutation/selection cases for n3..6. There
is no independently checked large CP-SAT proof certificate.

Fresh sources735000/1 preserve all1036shape/all83outputs/no adjacent doubles,
nine distinct initial labels/common[66,5], and all4input-word equalities. Their
complete stutter/isomorph profile is not matched. Generation conditioning is
explicit in PLAN.md and sources.json; these are calibration, not equal-difficulty
or significance controls. All actual data were previously exposed; no blind
prediction. Positive recovery would still prove compatibility only.

An initial driver API error (`SerializeToString` unavailable on the installed
proto wrapper) occurred before native fitting and was repaired by hashing the
text proto. No model semantics or evaluated parameters changed. Final code
hashes were frozen before tiny/full fitting and independently checked.

ResultSHA256 `{a['result_sha256']}`. AuditorSHA256 `{a['auditor_sha256']}`.
Exact corpus/code/model/source-key/decoded-input/log hashes in JSON receipts.

Next action must address unknown-key recovery with identifying information or
a substantively different inference principle. Do not repeat unchanged runtime,
seed or chart searches, and do not turn UNKNOWN into a construction exclusion.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    totalbranches=sum(x['branches'] for x in r['phases']);totalconflicts=sum(x['conflicts'] for x in r['phases'])
    scope=(f"N635two-variable-read13cardpair+5staticaux exactfullphysical inversepositions,commonreset/all4hypotheticalwords/noalphabetcap. "
           f"Unknown phases{[(x['name'],x['status']) for x in r['phases']]}, actualunrun{r['actual_unrun']};16workers180sseed735/nohints. "
           f"Searchstarted{all(x['search_started'] for x in r['phases'])},reportedbranches{totalbranches}/conflicts{totalconflicts}. "
           f"12exhaustive5040chartoracles+{a['local_position_cases']}localcases+2fullsupplied2072commandreplays independentPASS. "
           f"Freshsourcesfull1036/83/nodoubles/opening/wordties,stutterprofilenotmatched. Failedpositivegate noexclusion/key/PT. ResultSHA256={a['result_sha256']}")
    path=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8'))))
    if not any(x['id']=='N735' for x in rows):
        with path.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N735','Direct physical two-variable-read pivot unknown-key recovery','UNRESOLVED',scope,'experiments/two_read_pivot/RESULTS.md','Different identifying information/inference with successful unknown-positive recovery; not unchanged time/seed retries, supplied-key propagation as recovery, or UNKNOWN as pair-family exclusion.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8')
        new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(path)+'  ledger.csv',old);assert n==1
        manifest.write_text(new,encoding='utf-8')
    print('N735 recorded; no solution claim')


if __name__=='__main__':main()
