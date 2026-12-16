import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_LOCAL_COUNTER_DECISION_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json') and a['inputs_sha256']==sha(P/'inputs.json')
    assert not a['gate_passed'] and a['actual_control_fits']==0 and len(a['summary'])==2 and all(c['process_status']=='UNKNOWN_TIMEOUT' for c in a['summary']) and a['requested_solve_seconds']==180
    text='''# N181: entailed local counters verified; source gate still times out

Both views of the first fresh K26 source time out at the frozen90second search
budget. No witness or native statistics is returned. The capability gate fails;
the second K37 source pair and ALLactual/global/matched-control searches are
UNRUN. This is UNKNOWN, not a cipher/model exclusion or a failed plaintext.

The cipher hypothesis is exactly N179/N180. The only logical addition is an
at-most37 bound on each shifted support B. SEMANTICS.md proves it is entailed
by B being a rotation of shared U. It changes propagation, not feasible keys.
The679-body-prefix shape now has51671variables/281966clauses. All code copy/
replacement hashes are recorded; worker/process/runtime smoke code is byte-
identical to N180. Minisat22/python-sat1.9.dev17 plain solve(), no proof/hints.

Fresh keys181001(K26)/181002(K37), global views181101/181102, uniform circular
source as frozen in PROTOCOL.md. Only the FIRSTindependent source and its
equivalent relabeling are fitted. Human truth access is not claimed blinded;
workers get prefix jobs only. Two prepared sources/related views supply2054
original body cells and1127864 known-key literal-clause checks, NOTblind native
key/character recovery. The second source is prepared but unrun.

| Source attempt | Process status | Requested seconds | Parent wall seconds |
|---|---|---:|---:|
'''
    for c in a['summary']:text+=f"| {c['name']} | {c['process_status']} | 90 | {c['seconds']:.6f} |\n"
    text+='''
Parent exits0 after both deliberate deadline kills/reaps, child exit1, no
unexpected native failure. Solver statistics/model are UNAVAILABLE, not zeros.
No extension, retry, changed gate/support/seed or suffix repair. Regression
preflight exits0:96 reused tiny structural classifications with NEWformula
hashes,764 counter inputs, hard native process termination/reap. Independent
schema/source/job/CNF/process/gate audit passes and rejects3 damaged metadata
artifacts. It imports no producer/native solver. Native UNSAT is unverified
under this experiment; none is returned. No actual exclusion/proof exists.

N180 remains unchanged. These are different fresh source keys, so the result
does not identify a causal performance effect of the counters or explain old
timeouts. No justification for another unchanged budget extension is supplied.

Sole full data/corpus.json retains1036 symbols, previously exposed. Planned
prefix full[1:floor(2*n/3))679, suffix348, continuous clock,b=fullpos-1; other
coordinates zero-based/header-inclusive/half-open. Actual/control inputs were
prepared but never fitted. SamefixedN174joint0/1controls and global181501 would
receive equal90sec effort if the gate passed. No language/crib, network/game/
foreign cipher code execution/contact, historical key/meaning or solution.

| Artifact | SHA256 |
|---|---|
'''
    names=('PROTOCOL.md','SEMANTICS.md','setup.py','copy_map.json','encoding.py','worker.py','process.py','prepare.py','preflight.py','preflight.json','process_smoke.py','process_smoke.json','inputs.json','check.py','preflight_audit.json','run.py','report.json','audit.json')
    for n in names:text+=f'| {n} | {sha(P/n)} |\n'
    for rec in r['records']:
        for suffix in ('_job.json','_process.json','.cnf','.stdout','.stderr'):
            n=rec['name']+suffix;text+=f'| {n} | {sha(P/n)} |\n'
    text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N180'
    scope='N179/N180MODELUNCHANGED: entailed sum(Bpanel)=sum(U)<=37 localcounters/explicitprojection-extensionproof/newCNF51671vars281966clauses. Exactcopy-map/worker+processBYTEsame/Minisat22/plain90s/noProof. FIRSTfreshK26source+equivglobal BOTHUNKNOWN_TIMEOUT90EACH,parent90.406/90.359/intentionalchildkill1reaped/parentexit0/no key-statistics. SourcegateFAIL;secondK37pair+ALL4actual-global-matchedUNRUN;2fits180requested/noextension-retry-suffixrescue/NOTcausalcomparisonwithN180. Independent96tinyNEWschema/764counter/fullknownsource2054originalbodycells+relatedviews1127864suppliedclausechecks/twoexactworkerCNFs/processdeadline-gate3damagesPASS;NOTblindkey-charrecovery. NativeUNSATunverified/none/UNKNOWNNOTexclusion. Full1036/planned679prefix348suffix/b=fullpos-1/previouslyexposed/no actualfit-language-historicalkey-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N181','Entailed local shifted-support counters with fresh header-rank-phase decision capability','OBSERVED',scope,'experiments/header_local_caps/RESULTS.md','Substantively different calibrated inference or identifying evidence; not unchanged longer native budgets, supplied source key as recovery, local-bound equivalence as search capability, or failed prefix witness gate as model exclusion.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N181: entailed counters verified, first source pair timeout; actual unrun, unsolved.')
if __name__=='__main__':main()
