import csv,hashlib,io,json,math,os,re
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    result=json.loads((HERE/'result.json').read_bytes());source=json.loads((HERE/'source.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    assert source['seed']==892000 and not(HERE/'registration.json').exists()
    words=[source['words'][i][1:6]for i in range(3,9)];assert len({tuple(w)for w in words})==1
    expected=[sum(math.comb(t,r)*math.factorial(6)//math.factorial(6-r)for r in range(t+1))for t in range(5)]
    slack=json.loads((HERE/'auxiliary_slack.json').read_bytes());assert slack['old_optional_path_counts']==expected==[1,7,43,229,1045]and slack['maximal_path_count']==1
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),source_file_sha256=sha(HERE/'source.json'),
        key_sha256=digest(source['key']),input_words_sha256=digest(source['words']),ciphertext_rows_sha256=digest(source['rows']),
        coordinates='zero-based/header-inclusive/half-open',all_data_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    old=ROOT/'experiments/naugam_core_s7_revisit';coverage=json.loads((old/'coverage.json').read_bytes())
    actual=next((r for r in audit['outcomes']if r['tag']=='actual'),None)
    if actual is not None:
        target=next(r for r in coverage['included_cases']if r['parameter']==dict(d=34,s=7));assert target['experiment']=='N892'
        control=next(r for r in audit['outcomes']if r['tag']=='control')
        attempt=dict(experiment='N893',actual_status=actual['status'],control_status=control['status'],proof_checked=False,
            encoding='N892_plus_maximal_survivors',control_seed=892000,evidence='experiments/naugam_maximal_core/RESULTS.md')
        target['attempts'].append(attempt);target.update({k:v for k,v in attempt.items()if k!='evidence'})
        coverage['actual_status_counts']=dict(Counter(r['actual_status']for r in coverage['included_cases']))
        coverage['control_status_counts']=dict(Counter(r['control_status']for r in coverage['included_cases']))
        coverage['unresolved_actual_attempts']=[r['parameter']for r in coverage['included_cases']if r['actual_status']=='UNKNOWN']
        coverage['hashes']={str(p.relative_to(ROOT)):sha(p)for p in[old/'coverage.json',HERE/'audit.json',HERE/'result.json']}
        (HERE/'coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f} |"for r in audit['outcomes'])
    abstract_removed=sum(r['optional']and not r['maximal']for r in pre['pure'])
    report=f'''# Maximal-survivor propagation: physical keys preserved, recovery gated

N893 retains the entire N892physical/opening/nested-core formula and adds
984 four-literal reverse implications. Whenever a surviving panel's physical
head matches the selected common head, it must remain a survivor. A matching
panel can no longer be voluntarily discarded. No new variables are added:
703531 variables/3376938 clauses, full source1036cells/1037 states.

The physical model is unchanged:83cards,D34,rightS7,K41/front0..40/common
arbitrary deck before ordinaryraw0, emit then fixed-offset swap then rotate.
Universal no-doubles is a premise. No crib/PT equalities/language/nonce/
unknownreadset/key hints. The N889 induction constructs a maximal witness:
at a new shared nonheader label at most one surviving panel has a different
head, so retain the largest complete matching class; repeated labels lose
none. Thus physical feasibility is preserved under those premises.

All31440 tiny physical starting decks retain exactly the prior valid-key
sets. Both changed tiny formulas' projected root sets are independently
SAT-reenumerated; all16 inherited formulas are byte-checked plus every new
clause independently reconstructed. All512 abstract three-panel binary
arrays checked; {abstract_removed} old-compatible arrays become incompatible.
For example headwords000/000/001 with repeated sharedCT[10,11,10] worked
only by prematurely discarding a matching panel. This is a deliberately
stronger auxiliary condition on arbitrary arrays, not an asserted equivalence
there. All10 older83-card opening witnesses pass, including outliers.

The known control's six full matching input prefixes had1045 optional
survivor paths and now have1. This counts AUXILIARY witnesses for fixed
inputs; it is not1045 physical keys, recovered key bits or a search-speedup.

| Full case | Native result | Native seconds |
|---|---|---:|
{table}

Actual run: {audit['actual_run']}. The frozen plan permits actual fitting
only after this control recovers with full replay. If controlUNKNOWN, actual
is UNRUN, not excluded or tested. UNKNOWN never means incompatible. Native
UNSAT, if present, is scoped solver evidence without a checked proof.
SAT compatibility does not identify the historical cipher or plaintext.

Control is byte-identical source892000/key/words/rows from N892, not a newly
selected seed. All3375954 inherited clauses and984 added clauses, plus its
full known1037 states, were checked BEFORE native fitting. Source truth
remains outside the CNF-only read-only solver mount. It matches the actual
54-cell opening/lengths/all83 symbols/no doubles, not all repeats or a
statistical null. Old N892actual/control UNKNOWN remain unchanged.

Same pinned Painless/Kissat4/Horde16workers,12CPU24GiB600soft660outer, one
control attempt and conditional one actual attempt, no retry/warmstart/time
increase/seed tuning. Native tiny SAT/UNSAT/SAT checks precede the full run.
All16 full workers searched. New processes sequential versus old paired
processes: no isolated timing or solver ranking claim. Independent audit
checks every new clause, source identity, known/returned assignments/states,
stationary replay, image/options/mounts/resource/terminal logs and hashes.

Before any native fitting a copied-helper guard rejected an extra trailing
blank line from PowerShell. Only the guard's EOF-newline normalization was
corrected; initial script and setup_correction.json retained. Cipher model,
CNF, source and native budgets were unchanged.

Actual normalized41-slice coverage: {coverage['actual_status_counts']}.
Smaller/nonextendable read sets and other reset models remain outside that
slice. Full actual corpus is the sole analysis input; no silent truncation.
All data exposed/no holdout/blind prediction/p-value/established PT/key/
language/solution. Coordinates zero-based/header-inclusive/half-open.
Exact corpus, source, key, word and ciphertext hashes: input_hashes.json.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_maximal_core/preflight.py, then run.py and check.py.
Run scripts refuse to overwrite terminal records.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N892,')
    match=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert match and match.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    unresolved=any(r['status']=='UNKNOWN'for r in audit['outcomes'])
    row=['N893','Maximal nested-word survivor propagation with unchanged S7 source recovery gate','UNRESOLVED'if unresolved else'OBSERVED',
        'NEW reversechannel PrevAlive & Main[h] & PhysicalHead[h] => Alive; allN8923375954clauses/varsopsstates unchangedPREFIX+984clauses/no newvars. Same83D34rightS7K41/commonroot BEFOREraw0/full1036/noPTties crib nonce hints unknownR. Physical31440tinyroots completekeysets unchanged; changed2tinySATprojection independentlyreenumerated/all512abstractarrays/maximalstronger/'+str(abstract_removed)+'removed/10old83opening witnessesPASS. SameBYTEsource892000notresampled/fullknown3376938clauses1037states BEFOREnative. Fixedinput auxpaths1045to1 NOTphysicalkeycount. Native tinySATUNSATSAT then gatedcontrol16Kissat4PainlessHorde12CPU24GiB600soft660outer: '+detail+'. Actual_run='+str(audit['actual_run'])+'; controlUNKNOWN=>actualUNRUN. Independentoldprefix/alladdedclauses/knownreturnedphysicalstationary/native16workers/hash auditPASS. InitialEOFnewlineguardcorrectedBEFOREfit/noCNFmodelbudgetchange. OldN892UNKNOWNretained/noisolatedspeedup/noexclusion historicalPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_maximal_core/RESULTS.md',
        'If recovery fails use different identifying structure/readset scope; no unchangedlongerS7retry, auxiliary-pathcountasphysicalkeyentropy, abstractequivalenceclaim, actualUNRUNasnegative, UNKNOWNasexclusion or proof/keylanguage claim.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest()
    newpins=manifest[:match.start(1)]+newhash.encode()+manifest[match.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N893',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
