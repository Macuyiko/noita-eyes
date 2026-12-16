import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    a=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes());assert a['status']=='PASS'
    for p,v in a['hashes'].items():assert sha(ROOT/p)==v,p
    src=json.loads((HERE/'source.json').read_bytes());parent=ROOT/'experiments/naugam_nonce_resync_s8';assert sha(HERE/'source.json')==sha(parent/'source.json')
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),source_sha256=sha(HERE/'source.json'),key_sha256=digest(src['key']),words_sha256=digest(src['words']),rows_sha256=digest(src['rows']),
        source_seed=899000,source_reused_byte_identically=True,known_assignment_sha256=sha(HERE/'control_known.bin'),coordinates='zero-based/header-inclusive/half-open',all_actual_data_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    control=next(v for v in a['outcomes']if v['tag']=='control');actual=next((v for v in a['outcomes']if v['tag']=='actual'),None)
    old=json.loads((parent/'scope_result.json').read_bytes());scope=json.loads(json.dumps(old))
    scope['attempts'].append(dict(experiment='N900',control_status=control['status'],actual_status=actual['status']if actual else'UNRUN',encoding='root-causal plus conditional partner-uniqueness binary clauses',portfolio='16Kissat',control_seed=899000))
    scope.update(model_actual_status=actual['status']if actual else old['model_actual_status'],new_actual_run_status=actual['status']if actual else'UNRUN',strict_gate=a['strict_gate'],
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[parent/'scope_result.json',HERE/'audit.json',HERE/'result.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual is not None and actual['status']=='SATISFIABLE':
        physical=next(v for v in r['outcomes']if v['tag']=='actual')['validation']['physical']
        witness=dict(parameter=[83,33,8,41],key=physical['key'],heads=physical['inputs'],key_sha256=digest(physical['key']),heads_sha256=digest(physical['inputs']),corpus_sha256=inputs['corpus_sha256'],historical_key_or_plaintext_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    table='\n'.join(f"| {v['tag']} | {v['status']} | {v['native_seconds']:.6f} | {v['workers_with_conflicts']} |"for v in a['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: recovery gate not passed | — | — |'
    sizes='\n'.join(f"| {v['tag']} | {v['variables']} | {v['old_clauses']} | {v['added_binary_clauses']} |"for v in a['formulas'])
    report=f'''# Direct passive-partner uniqueness on identical nonce control

N900 appends binary clauses (-U_i,c,-U_j,c) for different nonce labels H_i!=H_j.
Proof: root labels are unique, so nonce positions differ; adding fixedD is
bijective, so partner positions differ; their root CARD labels P_i/P_j differ.
Both cannot equal c. No prime-size/no-double/horizon/PT assumption needed.
Rows with the SAMEnonce are skipped because their partners are identical.

Same83D33RIGHTS8/bodyK41/publicfirstANY0..82/commonroot/full1036 model as
N899 and N869. No newvariables, operations, states, keys, nonce restrictions,
crib/language/gauge/mask or ordinary-first clauses. This exposes an existing
physical consequence to Boolean propagation. It does not force later PT
equalities; different branch tests for the same card also obey uniqueness.

| Full case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
{table}

Requested native softlimit600s; observed native control time
{control['native_seconds']:.6f}s (overrun{max(0,control['native_seconds']-600):.6f}s).
It completed before the660s outer guard without external stop/OOM; the
budget was not manually extended.

Exact sourcekey AND all1036inputheads recovery gate:{a['strict_gate']}.
Actual run:{a['actual_run']}. UNKNOWN/different compatible key leaves actual
nativeUNRUN. Older N869actualUNKNOWN remains the model status if this run
adds no target result. Any nativeUNSAT is scoped evidence without checked
proof; SAT compatibility is not historical plaintext/key or a solution.

| Formula | Unchanged vars | Inherited clauses | Added binary clauses |
|---|---:|---:|---:|
{sizes}

ALLN899physical+causal clauses/variables/operations/states are byte-identical
prefixes. EXACTsource899000/key/words/CT/control_known.bin copied bytewise;
no source generator executed, new seed, repair or resampling. Same16Kissat4/
Horde/defaults12CPU24GiB600soft660outer, sequential onecontrol/conditional
oneactual. No retry/warmstart/time/setting changes. Non-deterministic sharing
prevents general timing/solver-ranking claims even on this identical input.
Old N899UNKNOWN and N869UNKNOWN attempts remain in scope_result.json.

Complete20520tiny roots and independent SAT-projected keysets preserved:
15480old cases plus5040new duplicate-nonce roots. New positive fixture
has[6,1]twice/[3,1]twice at n7D2S1K3; the two nonce6rows BOTHhave partner1
and trueU_i,1. A wrongly unconditional panel-at-most-one would reject it.
Conditional guard preserves all1680valid roots there. Header-double48keys,
body-double0keys and known83-card27cell resync prefix remain valid.
This is not brute enumeration of every83-card key or a target prefix fit.

Before ANYnative both full formulas' EVERYold/new clause reconstructed,
all inherited bytes checked, exact source identity/independent stationary
regeneration/all known clauses/1037states checked. Source includes W4input
23,31,1 versus normal23,14,1 for matching outputs66,5,49: a first mismatch
then matching CURRENT heads, not equal full decks. All83BODYlabels/all41
BODYheads/noBODYdoubles. Fixed root15=66/root81=5 apply ONLY to the source;
actual root remains arbitrary. Truth files outside readonly CNF-only mount.
Native headerdoubleSAT/bodydoubleUNSAT/resyncSAT smoke cases passed.

Independent audit repeats every old/new full clause, source identity,
known/returned physical+stationary states, prefixes, hashes/image/options/
caps/mount/search/terminal checks. Tiny preflight's initial unmatched bracket
was corrected before any experiment code executed; initial syntax file and
setup record retained, model/input/budget unchanged.

Full sole data/corpus.json1036 loaded; allactualdataexposed/no heldout
forecast/pvalue/statisticalnull/language/solution. Source54openingmatch
not every actual repeat; one recovery case not all-key reliability. Exact
corpus/key/input/CT hashes in input_hashes.json; raw0based/headerinclusive/
halfopen. Ordinary coverage and other parameters unchanged.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_partner_unique/preflight.py, run.py, check.py, then
report.py. Existing terminal records must not be overwritten/restarted.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N899,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{v['tag']} {v['status']} native{v['native_seconds']:.6f}"for v in a['outcomes']);unresolved=not a['strict_gate']or any(v['status']=='UNKNOWN'for v in a['outcomes'])
    row=['N900','Direct distinct-nonce passive-partner card uniqueness on identical N899source','UNRESOLVED'if unresolved else'OBSERVED',
        'NEW ONLYbinaryAMO(-U_i,c,-U_j,c) ifnonceHi!=Hj; nonceheads distinct/+D bijective/rootunique =>partnersdifferent. Skip duplicateH. ALLN899physical+causalvarsopsstatesclauses BYTEPREFIX/no newvars; control+126 actual+291. EXACTsource899000/key/words/CT/truth bytes reused/no generation/repair/seed. Same83D33rightS8K41/full83noncefirst/commonroot/full1036/noordinaryPTpolicy crib mask gauge hints language. Complete20520tinyroots independentSATprojectedsets incl5040duplicateHpositive/1680valid; same nonce6 P1bothtrue allowed. Headerdouble48/bodydouble0/83known27PREFIXresync preserved. Everyold/newformula+sourceknown1037states BEFOREANYnative. TinySATUNSATSAT then16Kissat4PainlessHorde12CPU24GiB600soft660outer: '+detail+'. StrictkeyAND1036heads gate='+str(a['strict_gate'])+' actual_run='+str(a['actual_run'])+'. Fullindependentallclause-prefix-source-state-nativehash auditPASS. No retries/settings/timeincrease/causalranking; syntaxonlyfixbeforeexecution retained. OldN899UNKNOWNandN869UNKNOWN preserved/ordinarycoverageunchanged. UNKNOWNnotexclusion/nativeUNSATnotcheckedproof/nohistoricPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_partner_unique/RESULTS.md',
        'Analyze actualSAT ifpresent; otherwise different identifying inference such as proved root-derived reference stream. No unchangedlongeruniqueness retry, duplicateHcliques, sourcecertificateasrecovery, targetUNRUNasnegative or UNKNOWNasexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N900',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
