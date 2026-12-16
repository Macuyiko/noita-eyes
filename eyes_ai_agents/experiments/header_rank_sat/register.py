"""Record failed bounded decision capability, not a cipher exclusion."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());s=json.loads((P/'inputs.json').read_text());assert a['status']=='PASS_MINISAT_HEADER_DECISION_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json')
    assert not a['gate_passed'] and a['actual_control_fits']==0 and len(a['summary'])==2 and all(c['process_status']=='UNKNOWN_TIMEOUT' for c in a['summary']) and a['requested_solve_seconds']==180
    text='''# N180: native lifecycle works; first full-size witness gate times out

Both the first fresh K26 source and its equivalent global relabeling reach the
90second search deadline without returning a witness. The capability gate fails.
The second K37 source pair and ALLactual/global/matched-control searches remain
UNRUN. No key/support or suffix prediction is returned. This is UNKNOWN at the
specified budget, not a proof of infeasibility or evidence against the model.

Model is unchanged from N179: body p=q(c)-q(header)-t mod83 with arbitrary shared
rank permutation q,q0=0, and unknown support<=37. No letter mapping, language or
plaintext is supplied. The copied encoding is byte-identical to N179,227273
clauses/24365variables at the original679-body-prefix shape. N179's Glucose3
runtime failures and its unrun decision gate remain unchanged.

New backend Minisat22/python-sat1.9.dev17 plain solve(), proof logging disabled,
default phases/order. No native UNSAT could constitute an exclusion here without
an independently checked proof; none is returned. Preliminary root-unit SAT
smoke exits0. Complete preflight reuses96 tiny structural fixtures and764 counter
assignments as regression checks, not new independent source calibration.
The preflight program exits0. Native hard-PHP child external deadline/kill/reap
passes, and the SAMEsupervise function used for fits passes a separate .02second
post-SOLVE_ENTER PHP termination check. No internal interrupt/limited-call API.

Fresh source generation uses seed180001(K26),180002(K37), independent uniform
support codes and circular emission, no coverage/no-double/shared-opening
conditioning. Global relabelings180101/180102 transport the q gauge, leave S
unchanged, and are equivalent views, not independent samples. Exact decoder key
hashes[q,S], all full source body codes and RNG metadata are retained in inputs.
Both pair workers freeze before evaluation. Workers receive only prefix jobs
and fixed code; truth and suffix are not inputs. Human truth exposure is not
claimed blinded. Fresh source does not mean an untouched historical target.

| Attempt | Result | Requested search seconds | Parent wall seconds |
|---|---|---:|---:|
'''
    for c in a['summary']:text+=f"| {c['name']} | {c['process_status']} | 90 | {c['seconds']:.6f} |\n"
    text+='''
Both children enter solving, run to the external90second SOLVE_ENTER deadline,
are explicitly killed and reaped with returncode1. These are intentional timeout
terminations, not the unexpected C0000409 failures in N179. Parent exits0 after
writing the complete terminal report. No retries, parallel source races, longer
budget, alternate seeds, source-parameter hints or changes during fitting.
Process polling .05seconds explains small wall overhead; raw monotonic entry/
start/end times, stdout/stderr hashes and kill reasons are preserved. The
105second spawn safety does not fire. Native model/statistics are UNAVAILABLE,
not zeros, because termination occurs before the result artifact is written.

Only one independent source(K26) was attempted; its relabeling is not a second
independent source. The other prepared source is unrun. The at-most37 witness
gate never required the exact planted q/S or character recovery; it failed even
the weaker verified-prefix-compatibility requirement. No planned inference can
be made from this about target letters, framing, language, uniqueness or meaning.

Independent checker imports no producer, native solver or process helper. It
copies only the small N179 independent schema/counter/circle helpers, then
reconstructs both exact worker CNFs and verifies job prefixes, known-source RNG/
keys/conjugate gauges, parent statuses/logs/reap/deadline, fitabsence, gate and
UNRUN list. Full source preparer checks include909092 known-key clause evaluations
across four related views;2054 original body cells replay physically. This is
supplied-key validation, not blind decision recovery. Three damaged job hash,
reaped flag and stdout hash artifacts are rejected. No native search trace or
missing solver statistics are claimed audited.

All1036 actual raw symbols remain in sole data/corpus.json. Actual values were
used only to prepare frozen future inputs/global/matched controls, not fitted.
The fixed first2 N174 joint controls preserve header, both raw split histograms,
literal N15 contexts and per-panel equality/history/no doubles; inferred q/S
counts are not asserted preserved. Those searches and target/global remain
unrun. Planned fit uses full[1:floor(2*n/3))679, suffix348, continuous clock;
b=fullpos-1, otherwise zero-based/header-inclusive/half-open. All actual data
previously exposed. No language fit, crib, HTTP/source/game execution or contact.

NEXT_ENCODING_NOTE.md records an UNTESTED logically entailed per-panel B mass
counter. It changes no current encoding or outcome and does not establish why
the current search failed. Any attempt requires new equivalence/capability
checks and frozen budgets; do not extend this run or revise its gate result.
No mechanism/key/plaintext/language/model exclusion or solution is established.

| Artifact | SHA256 |
|---|---|
'''
    for n in ('PROTOCOL.md','encoding.py','worker.py','process.py','prepare.py','preflight.py','preflight.json','hard_smoke.py','process_smoke.py','process_smoke.json','inputs.json','check.py','preflight_audit.json','run.py','report.json','audit.json','NEXT_ENCODING_NOTE.md'):
        text+=f'| {n} | {sha(P/n)} |\n'
    for rec in r['records']:
        for suffix in ('_job.json','_process.json','.cnf','.stdout','.stderr'):
            name=rec['name']+suffix;text+=f'| {name} | {sha(P/name)} |\n'
    text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N179'
    scope='N179qheader-phase model/encodingBYTEsame/S<=37/q0gauge/noletters. NEWMinisat22/plain/noProof runtime preflightCLEANexit0/96reusedtiny764counter/nativePHPparentkillreap+SAMEsupervise. FIRSTfreshK26source+equivalentglobalviewBOTHUNKNOWN_TIMEOUT90requestedEACH;parentwalls90.359/90.328/childreturn1intentionalkillREAPED/parentexit0;stats-modelUNAVAILABLEnotzero. DecisiongateFAIL before exactkey/charrecovery; secondK37pair+ALL4actual-global-matchedUNRUN/2fits180requested/no retry-longerdeadline-seedrepair. Independent2exactCNFs24365vars227273clausesEACH/process-logs-deadline-gate/3damagesPASS;2suppliedknownsources2054originalbodycells+relatedviews909092clausechecks NOTblindcapability. N179failuresUNCHANGED; untestedBcounter-noteNOTrefit-causeproof. Solefull1036/planned679prefix348suffix/b=fullpos-1/previouslyexposed/no language-key-meaning-model-exclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N180','Fresh Minisat22 header-rank-phase prefix-witness decision capability','OBSERVED',scope,'experiments/header_rank_sat/RESULTS.md','Substantive logically justified propagation/algorithm change with fresh frozen capability checks, or identifying evidence; not longer unchanged deadlines, supplied truth as recovered, timeout as exclusion, or retroactive gate pass.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N180: lifecycle verified, first witness gate timed out; actual search unrun, unsolved.')
if __name__=='__main__':main()
