import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    for name,h in a['hashes'].items():assert sha(ROOT/name)==h,name
    r=json.loads((HERE/'result.json').read_bytes());src=json.loads((HERE/'source.json').read_bytes())
    parent=ROOT/'experiments/naugam_partner_unique';old=json.loads((parent/'scope_result.json').read_bytes());scope=json.loads(json.dumps(old))
    control=next(v for v in a['outcomes']if v['tag']=='control');actual=next((v for v in a['outcomes']if v['tag']=='actual'),None)
    scope['attempts'].append(dict(experiment='N902',control_status=control['status'],actual_status=actual['status']if actual else'UNRUN',encoding='unconditional N901 root-derived reference paths',portfolio='16Kissat',control_seed=899000))
    scope.update(model_actual_status=actual['status']if actual else old['model_actual_status'],new_actual_run_status=actual['status']if actual else'UNRUN',strict_gate=a['strict_gate'],
                 hashes={str(p.relative_to(ROOT)):sha(p)for p in [parent/'scope_result.json',HERE/'audit.json',HERE/'result.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual and actual['status']=='SATISFIABLE':
        p=next(v for v in r['outcomes']if v['tag']=='actual')['validation']['physical']
        (HERE/'actual_witness.json').write_text(json.dumps(dict(parameter=[83,33,8,41],key=p['key'],heads=p['inputs'],corpus_sha256=sha(ROOT/'data/corpus.json'),historical_key_or_plaintext_established=False),indent=2)+'\n')
    table='\n'.join(f"| {v['tag']} | {v['status']} | {v['native_seconds']:.6f} | {v['workers_with_conflicts']} |"for v in a['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: recovery gate not passed | — | — |'
    sizes='\n'.join(f"| {v['tag']} | {v['old_variables']} | {v['variables']} | {v['old_clauses']} | {v['clauses']} | {v['reference_edges']} |"for v in a['formulas'])
    report=f'''# Root-derived reference paths in Painless

N901's protected-prefix deduction implies a no-nonce reference path from
the SAME root rotated RIGHT S. Added ONLY unconditional prefixes shared
by m DISTINCT nonce labels, avoiding all those nonce labels, with fewer
than m distinct body cards. Their reference initial state is root rotated S,
not a new deck. No reference/physical head ties, conditional long paths,
assumed common plaintext, crib, language, fixed target root or head hint.

The cipher hypothesis remains83D33 RIGHT S8/bodyK41/unrestricted first
head/common root/full1036. All N900physical+causal+uniqueness clauses and
variables/operations/states remain byte-identical prefixes. Appended
reference selectors/gates/states are a redundant consequence of that model.

| Case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
{table}

Source key AND all1036input heads exact recovery gate:{a['strict_gate']}.
Actual run:{a['actual_run']}. An UNKNOWN or different compatible key leaves
the actual native run UNRUN. Old N869actualUNKNOWN and N899/N900controls
remain recorded. This test does not treat the source certificate as recovery.

Requested600s native softlimit; observed control{control['native_seconds']:.6f}s,
overrun{max(0,control['native_seconds']-600):.6f}s. Outer660s was the frozen
guard; no manual timer extension/retry/seed change/portfolio tuning. Each
terminal record/log/container state is independently checked for no OOM or
external stop.16Kissat4/PainlessHorde/default12CPU24GiB; same pinned image/
binary as parent. Non-deterministic sharing prevents causal timing claims.

| Formula | Old variables | New variables | Old clauses | New clauses | Reference steps |
|---|---:|---:|---:|---:|---:|
{sizes}

All20520small root permutations checked; SAT-projected valid-key sets are
unchanged for all seven old fixtures, including header-double positive,
body-double negative, first partner encounter/resync, own-header stop and
duplicate-nonce positives. Known83-card resync PREFIX remains positive.
These are finite correctness checks, not all83!root enumeration. A redundant
reference extension exists for every physical key by N901's proof; all
SAT witnesses check reference arrays with an independent card-position
implementation. The new code never claims reference words equal every panel.

Before native, both full formulas' old byte prefixes and all appended
clauses/gates/variables/states are independently reconstructed. Exact source
899000/key/words/ciphertext copied unchanged; old truth bytes remain a
prefix of the extended known assignment. All1036physical outputs/1037
physical states, stationary replay and new reference states checked. The
source includes second-body outlier31versus14 and current-head resync1;
reference opening heads[23,14,1,1,9]. Source root bindings15=66/81=5 apply
only to the source. Tiny native SAT/UNSAT/resyncSAT smokes precede the run.

Full sole data/corpus.json1036 used; all target data previously exposed.
Source shares the actual54opening cells. No heldout prediction, statistical
score, language or historical solution claim. UNKNOWN is not exclusion;
native UNSAT would be scoped evidence without a checked proof. Code/input/
key/word/ciphertext hashes in manifest.json and audit.json. Coordinates
raw zero-based, header-inclusive, half-open. Other parameter scopes unchanged.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_reference_solver/preflight.py, then run.py, check.py,
report.py. Preserve terminal records; do not restart this test unchanged.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N901,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    outcomes='; '.join(f"{v['tag']} {v['status']} native{v['native_seconds']:.6f}"for v in a['outcomes'])
    row=['N902','N901 unconditional root-derived reference paths on exact N899control','UNRESOLVED'if not a['strict_gate']or any(v['status']=='UNKNOWN'for v in a['outcomes'])else'OBSERVED',
         'AppendONLY5referenceedges from SAMEroot rotatedS/no nonce swap; shared mDISTINCTheaders avoidingH/distinctprefixcards<m. No reference-physical head ties/conditional paths/PT equality/crib/language/newroot. ALLN900physical+causal+uniqueness clausesvarsopsstates byteprefix; +3275vars/+15780clauses each. Same83D33RIGHTS8K41/full83first/commonroot/full1036. Exactsource899000/keywordsCT reused no generation/resampling; oldtruthbytes prefix/all1037physicalstates and new reference extension before ANYnative. Complete20520tinyroots/SATprojectedvalidkeysets preserved7fixtures inclheaderdouble/bodydouble/resync/ownheaderstop/duplicateH; known83PREFIXresync positive. Independent allappendedclauses/gates/states and oldbytes audit before/after. Same16Kissat4/PainlessHorde12CPU24GiB600soft660outer/smokesSATUNSATSAT then '+outcomes+'. ExactkeyAND1036heads gate='+str(a['strict_gate'])+' actualrun='+str(a['actual_run'])+'. OldN869actualUNKNOWN preserved ifactualUNRUN. No retry/timeextension/seed/settingchanges/causalranking; no checkedproof/PTkeylanguage/solution. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_reference_solver/RESULTS.md',
         'Inspect recovered actual if any; otherwise change attack rather than repeat unchanged recovery. Conditional long reference paths require own validity/extension audit; content-directed attacks require explicit crib/alphabet hypotheses and full selection accounting.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest()
    newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N902',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,
                previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
