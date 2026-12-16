import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    src=json.loads((HERE/'source.json').read_bytes());cert=audit['source'];assert src['parameter']==[83,33,8,41]and src['seed']==899000
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),key_sha256=digest(src['key']),words_sha256=digest(src['words']),rows_sha256=digest(src['rows']),source_sha256=sha(HERE/'source.json'),
        first_head_cap=83,body_head_cap=41,coordinates='zero-based/header-inclusive/half-open',actual_cells_loaded=1036,all_data_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    control=next(v for v in audit['outcomes']if v['tag']=='control');actual=next((v for v in audit['outcomes']if v['tag']=='actual'),None)
    scope=dict(model='public full-domain nonce then original front41-body Naugam',parameter=[83,33,8,41],
        model_actual_status=actual['status']if actual else'UNKNOWN',new_actual_run_status=actual['status']if actual else'UNRUN',strict_gate=audit['strict_gate'],proof_checked=False,
        attempts=[dict(experiment='N869',actual_status='UNKNOWN',control_status='UNKNOWN',encoding='bare physical',portfolio='8Kissat+8Cadical',old_result_sha256=audit['old_attempt_preserved']['old_result_sha256']),
            dict(experiment='N899',actual_status=actual['status']if actual else'UNRUN',control_status=control['status'],encoding='N898root-passive-card-causal',portfolio='16Kissat',control_seed=899000)],
        ordinary_coverage_unchanged=True,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'audit.json',HERE/'result.json',HERE/'old_physical_prefix.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual is not None and actual['status']=='SATISFIABLE':
        physical=next(v for v in r['outcomes']if v['tag']=='actual')['validation']['physical']
        witness=dict(parameter=[83,33,8,41],key=physical['key'],heads=physical['inputs'],key_sha256=digest(physical['key']),heads_sha256=digest(physical['inputs']),corpus_sha256=inputs['corpus_sha256'],historical_key_or_plaintext_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    table='\n'.join(f"| {v['tag']} | {v['status']} | {v['native_seconds']:.6f} | {v['workers_with_conflicts']} |"for v in audit['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: strict recovery gate not passed | — | — |'
    sizes='\n'.join(f"| {f['tag']} | {f['variables']} | {f['physical_clauses']} | {f['added_clauses']} | {f['eligible_pair_cells']} |"for f in audit['formulas'])
    report=f'''# D33/S8/K41 nonce revisit with full exception-and-matching-input control

N899 revisits N869's exact public-nonce model:83cards,D33,RIGHTS8,body
inputs0..40, common arbitrary root BEFORE raw0. First output selects ANY
root card0..82, same swap/rotation once. No nine free decks, ordinary-first
clauses, crib/PT equality policy/language/gauge/unknownmask/key hints.
This body41model includes original front37body inputs at the SAME D/S.
It does not cover arbitrary smaller read masks or every offset/model.

| Full1036 case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
{table}

Strict exactsourcekey AND all1036inputheads gate:{audit['strict_gate']}.
Actual run:{audit['actual_run']}. SourceUNKNOWN/different compatible key
means actualUNRUN; old targetUNKNOWN then remains the model status.
NativeUNSAT, if present, is scoped solver evidence WITHOUT checked proof.
SAT compatibility is not a historical key/PT/solution. UNKNOWN never excludes.

BYTE-IDENTICAL N898bare+root-passive-card causal encoder/oracle/generic
auditor. P_i=root[noncehead_i+D]; eligible shared openings stop before
an own nonce label/CTdifference. First input mismatch occurs exactly at
first P_i/P_j encounter; later CURRENT heads may match again. No restart
on later matching islands or always-unequal rule. N869had none of these
causal clauses. EVERY3399632oldphysical clauses/709030variables/allops/
1037states are byte-identical prefixes of the new actual formula.
Old N869actual/control UNKNOWN retained as a separate historical attempt.

| Prepared formula | Total vars | Old physical clauses | Added causal clauses | Eligible pair/cells |
|---|---:|---:|---:|---:|
{sizes}

New control899000 deliberately exercises an exception and then matching
current inputs. Nonce heads41..49 outside body window; actualfirst9labels
assigned there. Root15=66 and root81=5 ONLY in the source. First body head23
all rows; second head14 normally, but W4(index7/nonce48)31. Its passive card
is5. At the next output49, B6current heads match again (head1). Example
normal input word{cert['normal_word']}, outlier{cert['outlier_word']} including
nonce. Full deck states are not claimed to resynchronize.

Unbound actualdesiredoutputs raw3..5 follow the same first-common-unused-
root-token rule as N898; one remaining-key shuffle/random tails899000.
No seed/binding/head repair or resampling. Source matches exposed actual54
opening/full1036lengths, all83BODYlabels/all41BODYheads/noBODYdoubles.
Header doubles stay legal. These fixed bindings constrain ONLY the source,
not target CNF. Independent stationary-token reconstruction reproduces all
key/word/construction choices, including first-hit raw2 and equal current
heads again raw3. {cert['hit_flags_true']}positive shared-prefix hit flags;
the full control now exercises logic not used by N898's NO-HIT source.

Before ANY native call both full formulas, every old/new clause, source
known assignment and1037states were checked. Old proof4195configs/
262076canonicalprefixes/35098resync cases and15480complete tiny-root SAT
projections reused BYHASH with unchanged code, not new enumeration claims.
Copied native header-doubleSAT/body-doubleUNSAT/resyncSAT smoke cases pass.
Truth files outside read-only CNF-only solver mount. Final independent
audit repeats every full formula clause, source key/word/stationary physics,
returned assignments, old prefix, input/code/CNF/image/log hashes and
native caps/mount/search/terminal checks.

Pinned Painless16Kissat4/Horde/defaults12CPU24GiB600soft660outer sequential,
one control/conditionaloneactual. No retry/warmstart/time increase/seed or
settings sweep. Old N8698Kissat+8Cadical/source827000/scheduling differ;
new source/cuts/portfolio prevent an isolated speedup attribution. Its old
control remains unrecovered, never rewritten as a passed gate. This one
planted case is not reliability over all nonce keys.

All1036actualcells from sole data/corpus.json loaded, all data exposed,
fullfit/no heldout forecast/pvalue/statisticalnull. Source54opening match
not every actual repeat, and no actual plaintext assumption follows from
its constructed mismatch. Ordinary coverage and unrelated nonce settings
unchanged. Exact source/key/input/ciphertext hashes in input_hashes.json;
raw0-based/headerinclusive/halfopen. Puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_nonce_resync_s8/run.py, then check.py and report.py.
Existing terminal records must not be overwritten/restarted.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N898,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{v['tag']} {v['status']} native{v['native_seconds']:.6f}"for v in audit['outcomes'])
    unresolved=not audit['strict_gate']or any(v['status']=='UNKNOWN'for v in audit['outcomes'])
    row=['N899','D33 S8 K41 public-nonce causal revisit with full exception and input-match control','UNRESOLVED'if unresolved else'OBSERVED',
        'SAME N86983D33rightS8K41 commonroot BEFOREpublicraw0/full83first/body41/full1036/noordinaryPTclauses crib nonce-role-fact mask gauge hints. Oldactual/controlUNKNOWN retained; ALL3399632physicalclauses709030varsops1037states byteidentical prefix. BYTEIDENTICALN898causalencoder/proofauditor; proof4195configs262076prefixes35098resync/15480tinyroots reusedhash. NEW899000fullsource nonce41..49/root15=66/root81=5 SOURCEONLY; actual54opening; bodyheads23then14exceptW4=31thenB6all1; partner5 hitraw2/currentheadmatchraw3; no full-state resyncclaim. Firstcommon-unused-token freshbindings/one shuffle randomtails/noresampling;all83BODYlabels41BODYheads/noBODYdouble/fullknown+everyformula BEFOREANYnative. Native tinySATUNSATSAT then16Kissat4PainlessHorde12CPU24GiB600soft660outer: '+detail+'. ExactkeyAND1036heads gate='+str(audit['strict_gate'])+' actual_run='+str(audit['actual_run'])+'. Fullindependentoldprefix/allclause-source-state-nativehash auditPASS. No retries/settings/budgetincrease/isolatedspeedup; old8+8/control differs. No all-keyreliability/UNKNOWNexclusion/nativeUNSATcheckedproof/historicalPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_nonce_resync_s8/RESULTS.md',
        'Analyze frozenactualSAT ifpresent; otherwise genuinely different identifying inference/calibrated method. No unchangedlongerS8nonce retry, oldUNKNOWNerasure, sourcefixedbindingsasactualconstraints, sourceexceptionasactualPTfact, currentheadmatchasfullstateidentity or UNKNOWNasexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N899',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
