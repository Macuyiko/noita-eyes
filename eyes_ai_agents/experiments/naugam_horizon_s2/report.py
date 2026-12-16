import csv,hashlib,io,json,os,re
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());result=json.loads((HERE/'result.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    source=json.loads((HERE/'source.json').read_bytes());assert source['parameter']==[83,35,2,37]and source['seed']==896000
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),source_file_sha256=sha(HERE/'source.json'),key_sha256=digest(source['key']),
        input_words_sha256=digest(source['words']),ciphertext_rows_sha256=digest(source['rows']),coordinates='zero-based/header-inclusive/half-open',all_data_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    prior=ROOT/'experiments/naugam_window37';old=json.loads((prior/'scope_result.json').read_bytes());ordered=json.loads((HERE/'scope_inventory.json').read_bytes())['ordered_survivors']
    control=next(r for r in audit['outcomes']if r['tag']=='control');actual=next((r for r in audit['outcomes']if r['tag']=='actual'),None)
    records=[]
    for row in ordered:
        one=dict(parameter=dict(d=row['d'],s=row['s'],k=37),actual_status='UNRUN',control_status='UNRUN',proof_checked=False)
        if row['s']==1:one.update(actual_status=old['actual_status'],control_status=old['control_status'],experiment='N894',strict_gate=True)
        if row['s']==2:one.update(actual_status=actual['status']if actual else'UNRUN',control_status=control['status'],experiment='N896',strict_gate=audit['strict_gate'])
        records.append(one)
    scope=dict(model='original front37/delta37 common-root ordinary-raw0 Naugam',cases=records,
        actual_status_counts=dict(Counter(r['actual_status']for r in records)),other_K37_and_old_K41_scope_not_covered=True,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[prior/'scope_result.json',HERE/'result.json',HERE/'audit.json',HERE/'scope_inventory.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual is not None and actual['status']=='SATISFIABLE':
        phys=next(r for r in result['outcomes']if r['tag']=='actual')['validation']['physical']
        witness=dict(parameter=[83,35,2,37],key=phys['key'],heads=phys['inputs'],key_sha256=digest(phys['key']),heads_sha256=digest(phys['inputs']),corpus_sha256=inputs['corpus_sha256'],historical_key_or_plaintext_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f} |"for r in audit['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: recovery gate not passed | — |'
    report=f'''# Opening-horizon propagation at original D35/S2/K37

N896 keeps every N894physical/opening/nested/maximal clause/variable/state
and appends4403 proved N895horizon clauses, with no new variables or
operations. At83D35rightS2K37, shared beginnings force all heads equal
through raw[1:6).37 spanning-star cell ties yield2738head clauses;45
conditional first-swap partner exclusions yield1665root clauses. Existing
opening clauses can overlap; counts are not independent observations.
Full control637179variables/3078369clauses/1037states/1036cells.

Model: emit deck[h], swap h,h+35 modulo83, rotate RIGHT2; h in0..36.
One arbitrary root resets BEFORE ordinaryraw0 in all panels. No PTties
apart from model-proved consequences, no crib/language/nonce/unknownmask/
gauge/key hints. N895's INTEGER nonwrappedK<=D+S<=n-K,S>0 premises hold.
Outside those premises no horizon cuts are added. Partners skipped D0.
No extending past L=floor((n-D-K)/S)=5 or applying later isomorph equality.

| Full case | Native result | Native seconds |
|---|---|---:|
{table}

Exact sourcekey AND all1036sourceheads recovery gate:{audit['strict_gate']}.
Actual run:{audit['actual_run']}. A different compatible control key does
not pass. UNKNOWN/different-key leaves actualUNRUN, never excluded.
NativeUNSAT is scoped solver evidence WITHOUT independently checked proof.
SAT is conditional compatibility, not historical cipher/key/PT/solution.

First unrun front37/delta37 case from ordered N894inventory; previousD36S1
results remain unchanged. Source896000 is new, one seed/one constructor
pass: unchanged first-common-unused-root-token rule matching actual54cells,
then one remaining-label shuffle and random tails. Full lengths/all83/no
doubles; no resampling/repair/hyperparameter selection. Independent stationary
token construction reproduces all key/head/token choices. Source truths stay
outside the native read-only CNF-only mount.

Before ANY native fitting all known source clauses/1037 states and every
physical/opening/nested/maximal/horizon formula clause were checked. Tiny
complete757200root cases retain exact previous feasible key sets under new
clauses, all18new SAT-projected sets independently re-enumerated with
stationary decoding; all old tiny clauses byte-identical prefixes. All10
N87583opening witnesses survive, including9third-head outliers beyond their
L1safe bound. This tests boundary handling, not forced universal equality.
The N895560config/4475canonical-prefix proof audit reused by hash.

Independent final audit verifies every full old/new clause, full known and
returned physical/stationary states, source reconstruction, input/key/CNF/
source/image/log hashes,16worker search/caps/mount/terminal records. Native
tinySAT/UNSAT/SAT checks passed. Painless16Kissat4/Horde/defaults12CPU24GiB,
600soft660outer, onecontrol and conditionaloneactual, sequential. No retry,
warmstart, longer budget, seed/settings sweep. Different parameter/source/
constraints prevent isolated speedup or solver ranking claims.

During preflight a schema comparison guard initially compared live tuples
with JSON lists. Only JSON normalization in that guard was corrected before
fitting; initial script/setup_correction retained. Model/CNF/source/budget
unchanged. No invalid historical run reclassified.

Separate front37/delta37 necessary-survivor scope:{scope['actual_status_counts']}.
OldK41coverage unchanged, not allK37/arbitraryreadsets covered. All actual
1036cells loaded as sole data/corpus.json, all data exposed/no holdout/
prediction/pvalue/statisticalnull. Source matches opening/lengths/alphabet/
no doubles, not every repeat. Exact key/word/input hashes in input_hashes.json.
Coordinates raw0-based/header-inclusive/half-open. Puzzle remains unsolved.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_horizon_s2/preflight.py, run.py, check.py, then report.py.
Existing terminal runs must not be overwritten or restarted.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N895,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    unresolved=not audit['strict_gate']or any(r['status']=='UNKNOWN'for r in audit['outcomes'])
    row=['N896','Proved opening-horizon head and root-partner channels at next D35 S2 K37','UNRESOLVED'if unresolved else'OBSERVED',
        'NEW N895redundanthorizoncuts onBYTEIDENTICALN894physical+opening+nested+maximal prefix; NOnewvarsopsstates. Original83D35rightS2K37/commonroot BEFOREordinaryraw0/full1036/no crib nonce unknownR gauge hints language/middlePTpolicy. L5/37starcells2738headclauses+45partner1665rootclauses=4403;637179vars3078369clauses1037states. Complete757200tinyroots/18SATprojections oldsets preserved/prefixbytes/audit;10old83openingwitnesses incl9raw2outliers surviveL1. New896000once common-unused-token actual54opening/all83/no doubles/fullknown+EVERYformula clause BEFOREnative/independentstationarysource. Native tinySATUNSATSAT then16Kissat4PainlessHorde12CPU24GiB600soft660outer: '+detail+'. StrictkeyAND1036heads gate='+str(audit['strict_gate'])+' actual_run='+str(audit['actual_run'])+'. No retries/resampling/seed-settings/budgetextension/isolatedspeedup. Independentfullclause-state-source-native16workerterminal-hash auditPASS. InitialtupleJSONguardnormalizedBEFOREfit/modelunchanged. Separate37scope'+str(scope['actual_status_counts'])+'; oldK41unchanged/notallK37. UNKNOWNnotnegative/UNSATnotcheckedproof/nohistoricalPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_horizon_s2/RESULTS.md',
        'Analyze actualSAT if present; otherwise next unrun only with separate calibration or stronger identifying inference. No unchangedD35S2retry, horizonboundpastL, wrappedoffsetextension, forcedmidmessagePTpolicy, controlUNKNOWNasrecovery or necessarysurvivorsaskeys.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N896',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
