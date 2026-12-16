import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes());matched=json.loads((HERE/'matched_controls.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json') and a['matched_controls_sha256']==sha(HERE/'matched_controls.json')
    fits=r['phases']+matched['fits']+([r['actual']] if r['actual'] else [])
    table='\n'.join(f"|{x['name']}|{x['status']}|{x['budget']}|{x['seconds']:.3f}|{x['branches']}|{x['conflicts']}|{' '.join(x['search_start_lines'])}|" for x in fits)
    actual=r['actual'];assert actual is not None
    text=f'''# N740: parity-coupled pair construction remains unresolved

Actual{actual['status']} after{actual['seconds']:.3f}s with16workers. No actual
chart, physical cipher key, plaintext, language or exclusion. Both original and
two fresh equal-budget generated geometry controls fit. Baseline is unsolved.

## Specific construction outside N739

For a card permutation p, readout action is(p(a),p(b))if p even, and(p(b),p(a))
if p odd. Parity is computed from p, not fitted independently per symbol/edge.
Coordinate reversal commutes with card relabeling, so these maps form a group
action. N739certifies the ordinary pointwise action, which is different. Its
proof is unchanged and does not transfer to this representation.

CONSTRUCTION.md gives a concrete reversible9-card implementation: choose ordered
nonpivot positions, emit their card identities in an order determined by deck
parity, cycle them through pivot, then swap fixed positions1/2. Normal moves
toggle parity. Diagonal inputs use a pivot swap then the same fixed swap, so
they preserve parity. Two auxiliary inputs are identity moves. All81ordered
pair outputs plus2auxiliaries;66input commands. Pair/diagonal outputs cannot
immediately repeat under those branches; static auxiliaries CANrepeat. No
universal no-doubles or actual language/input alphabet is claimed. The parity
is derived from the9-card state, not an extra independent key/state bit.

The fit is ONLY a necessary relative-action chart:68connected labels into
72off-diagonal ordered pairs. Neither physical history, remaining15labels,
initial deck nor command-to-letter map is fitted. The sole full1036corpus
supplies all four hypothetical equal-input maps at zero-based/header-inclusive/
half-open E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
The68-label necessary component is explicit, not a substituted shorter corpus.
Observed isomorphism does not establish these input identities.

## Complete stutter restriction and calibration

For even p, fixed ordered outputs count f(f-1), f=fixed cards. For odd p they
count2t,t=card transpositions. An odd9-card permutation cannot have8fixed
outputs:4transpositions would already consume8cards and have EVENparity.
Thus the8fixed main eyes force even p and f>=4. The distinct3-label chain rules
out involutions. Only card types1^6+3 and1^4+5remain. All30card cycle partitions
were checked literally before fitting. First three generator parities are free,
constrained EXACTLY by inversion count modulo2. No nonexistent raw closed-cycle
restriction was used. Global coordinate reversal and card conjugacy gauges valid.

Twelve n3full-map fixtures enumerate all720charts each, compatible counts
`{a['tiny_valid_chart_counts']}`; all native outcomes match. Independent parity
uses cycle decomposition, not the producer's inversion calculation. Group-action
composition tests{r['mechanics']['action_compositions']}, known inverse prototype
steps{r['mechanics']['prototype_inverse_steps']}; independent inverse-position
audit checks6336covariance steps/1080normal-diagonal taboo cases/48auxdoubles.

## Frozen fits and diagnostics

|Dataset|Status|Cap seconds|Phase seconds|Branches|Conflicts|Search start|
|---|---|---:|---:|---:|---:|---|
{table}

CP-SAT9.15.6755,16workers for full fits, seed740/no hints/no retries. Complete
search logs retained. Actual search begins0.66s, so UNKNOWNis not presolve-only.
Generated partial-map sources preserve domains26/28/27/11,8fixed stutter eyes+
chain and true inducing card actions; they are GEOMETRYcontrols, not full1036
physical-history/meaning recovery or equal-difficulty/null controls. All returned
charts/parities/induced maps literally replay. First-feasible selection is fixed.

Budget deviation and correction: original plan controls120s/actual180s violated
the equal-budget rule. Preserve those receipts; do not relabel their caps. Fresh
740002/3controls use the same frozen generator/model/settings with180s, specified
in CONTROL_ADDENDUM.md before their outcomes. No actual retry or parameter/source
conditioning change. Additional controls started near the end of the actual run;
timings are not an isolated performance benchmark. Actual data/outcome already
exposed, no blind discovery or statistical significance inference. These checks
show recovery on these geometry instances, not guaranteed recovery on all keys.

Native actualUNKNOWNneither excludes the action nor demonstrates a compatible
chart. Even SATwould establish necessary compatibility only, not the concrete
prototype's physical fit, much less a message. No full-size proof certificate.
Do not turn the timeout into exclusion or automatically retry time/seed settings.

The independent auditor imports no producer. It rechecks tiny complete oracles,
cycle inventory, parity-coupled maps, all generated/fitted witnesses, actual
raw-map extraction, log/settings/hashes and prototype covariance/taboos. N739's
verified ordinary-action boundary remains intact. No core-minimality claim.

ResultSHA256 `{a['result_sha256']}`.
Matched controlsSHA256 `{a['matched_controls_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Exact corpus/model/code/source/key/map/log hashes are in the JSON receipts.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N740' for x in rows):
        scope=(f"NewspecificS9parity-coupledordered-pair action phi_p=(p(a),p(b))reversediffodd, outsideN739; exact inversionparity, stutteronly1^6+3/1^4+5 by30types. Necessary68into72/full1036fourwordhypotheses,notphysicalkey. "
               f"ActualUNKNOWN{actual['seconds']:.3f}s16workers{actual['branches']}branches/search0.66s. Original120scontrols1.342/7.501SAT; budgetdeviationcorrectedfresh740002/3same180sSAT7.427/110.149, no actualretry/no timing-significance. "
               f"12all720chartoracles/group7128compositions/prototype264inverses+independent6336covariance1080taboo48auxdouble/maps/parity/loghash auditPASS. Noactualchart/PT/exclusion. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N740','Parity-coupled nine-card ordered-pair readout','UNRESOLVED',scope,'experiments/parity_twisted_pairs/RESULTS.md','New identifying constraints/complete physical inference or different calibrated search principle; not unchanged runtime/seed retries, ordinary-action certificate transfer, geometry charts as cipher keys, or UNKNOWN as exclusion.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N740 recorded; parity-coupled action unresolved, no message')


if __name__=='__main__':main()
