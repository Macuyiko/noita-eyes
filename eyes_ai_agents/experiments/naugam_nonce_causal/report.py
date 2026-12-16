import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    a=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes());assert a['status']=='PASS'
    for p,v in a['hashes'].items():assert sha(ROOT/p)==v,p
    source=json.loads((HERE/'source.json').read_bytes());branch=json.loads((HERE/'branch_coverage.json').read_bytes())
    z=json.loads((HERE/'control_schema.json').read_bytes());t=(HERE/'control_known.bin').read_bytes()
    assert branch['shared_prefix_hit_flags_true']==sum(t[v]for c in z['causal']['channels']for v in c['hits'])==0
    assert branch['body_heads_used']==37 and branch['body_output_labels_used']==83
    inputs=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),key_sha256=digest(source['key']),words_sha256=digest(source['words']),rows_sha256=digest(source['rows']),
        source_sha256=sha(HERE/'source.json'),theorem_sha256=sha(HERE/'THEOREM.md'),coordinates='zero-based/header-inclusive/half-open',first_head_cap=83,body_head_cap=37,actual_cells_loaded=1036,all_data_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
    control=next(v for v in a['outcomes']if v['tag']=='control');actual=next((v for v in a['outcomes']if v['tag']=='actual'),None)
    scope=dict(model='full-domain public nonce then original front37-body Naugam',parameter=[83,36,1,37],control_status=control['status'],actual_status=actual['status']if actual else'UNRUN',
        strict_recovery_gate=a['strict_gate'],ordinary_first_coverage_unchanged=True,old_N869_d33_s8_k41_unchanged=True,proof_checked=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'audit.json',HERE/'result.json',HERE/'branch_coverage.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual is not None and actual['status']=='SATISFIABLE':
        physical=next(v for v in r['outcomes']if v['tag']=='actual')['validation']['physical']
        witness=dict(parameter=[83,36,1,37],key=physical['key'],input_heads=physical['inputs'],key_sha256=digest(physical['key']),heads_sha256=digest(physical['inputs']),
            corpus_sha256=inputs['corpus_sha256'],historical_key_or_plaintext_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    table='\n'.join(f"| {v['tag']} | {v['status']} | {v['native_seconds']:.6f} | {v['workers_with_conflicts']} |"for v in a['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: strict recovery gate not passed | — | — |'
    sizes='\n'.join(f"| {f['tag']} | {f['physical_variables']} | {f['added_variables']} | {f['physical_clauses']} | {f['added_clauses']} | {f['eligible_pair_cells']} |"for f in a['formulas'])
    report=f'''# Root passive-partner causes first divergence: nonce37 recovery test

N898 combines a new exact model-conditional input-divergence theorem with
redundant root-key channels on the unchanged bare N869physical nonce engine.
Public raw0 selects ANYcard in one common root, applies swapD/rightS once;
body heads use0..36. Parameter83D36rightS1K37. No9free decks, ordinary-first
opening clauses, crib/language/nonce-role-as-fact/unknownmask/gauge/key hints.
This differs from N894ordinaryfirst and old N869D33S8K41 mixed-portfolio
UNKNOWN; those results and their coverage remain unchanged.

Let P_i be the root card beside nonce H_i at distanceD. For two distinct
nonces, in their shared body prefix BEFORE an own nonce label or CTdifference,
the FIRST input mismatch occurs exactly when P_i or P_j first appears.
Whole words agree iff neither partner has occurred. Later CURRENT inputs
can resync. New proxies bind P_i to actual root[h+D] under each nonce
selector, exact equality tests and prefix-OR flags. Neither current hit
forces equal heads; first hit forces unequal heads; after a previous hit
no current-head inequality is imposed. No restarting at later isomorphs.
Proof and boundaries in THEOREM.md.

| Full case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
{table}

Strict exact sourcekey AND all1036heads recovery gate:{a['strict_gate']}.
Actual run:{a['actual_run']}. UNKNOWN or a different compatible source key
leaves actualUNRUN. No UNKNOWN exclusion. Any nativeUNSAT is scoped solver
evidence WITHOUT independently checked proof; SAT compatibility is not a
historical cipher/key/PT or solution.

| Formula | Physical vars | Added vars | Physical clauses | Added clauses | Eligible pair/cells |
|---|---:|---:|---:|---:|---:|
{sizes}

Every original physical clause/operation/state preserved. Independent auditor
reconstructs ALL physical and new clauses and exact variable allocation.
4195complete tiny parameter/nonce-pair configurations cover262076canonical
prefixes/524152physical identity-reverse replays through explicit depth4,
including35098post-mismatch matching-current-head cases. Independent stationary
positions identify initially changed nonnonce labels and verify first
mismatch/trace hashes. D/S zeros/wraps and repetitions included. General
scope comes from induction/label equivariance, not83! enumeration.

Complete15480tiny roots and independent SAT-projected sets preserved. Header
double remains legal48keys; body double0keys at universal-no-body-double
parameters. Pair/resync/ownnonce-stop fixtures12/624/600keys respectively.
N897known83-card27-cell construction passes every new clause and full physical
replay for that PREFIX ONLY, including immediate input resync. This is not
a full1036 key recovery. Three native smoke cases SAT/UNSAT/SAT pass.

Before ANYnativefit source898000 generated ONCE with nonce heads37..45
outside body window, unchanged first-common-unused-root-token construction
matching actual54opening, one remaining-key shuffle/random tails. No repair,
resampling or seed selection. Full1036lengths/all83/noBODYdoubles; header
double not banned. Independent stationary token construction reproduces
key/words/token choices. Every known control clause and1037states checked
before fitting; truth files outside readonly CNF-only solver mount.

Control uses all37bodyinputs/all83bodyoutputlabels, but its shared openings
take only the NO-PARTNER-HIT branch ({branch['shared_prefix_hit_flags_true']}
true among{branch['shared_prefix_hit_flags_total']}hit flags). Exception/resync
branches have complete tiny and explicit83-prefix validation, not a full
branch-exercising recovery control. One planted result does not establish
reliability over all nonce keys. Control matches exposed54opening/lengths/
alphabet/noBODYdoubles, not all actual repeats or a statistical null.

Pinned Painless16Kissat4/Horde/defaults12CPU24GiB600soft660outer sequential
onecontrol/conditionaloneactual. No retry/warmstart/time extension/seed or
settings sweep. Worker/search/image/caps/mount/terminal/hash auditPASS.
Different parameter/model/source/portfolio than earlier runs prevents isolated
speedup claims. Full actual1036sole data/corpus.json loaded; all data exposed,
fullfit/no holdout/pvalue/blind forecast/language/solution. Exact corpus/key/
input/CT hashes in input_hashes.json; raw0-based/headerinclusive/halfopen.

Commands: uv.exe run --no-project python -B
experiments/naugam_nonce_causal/theory.py; then uv.exe run --no-project
--with python-sat==1.9.dev22 python -B preflight.py/run.py/check.py at that
directory, then report.py. Existing terminal runs must not be overwritten.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N897,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{v['tag']} {v['status']} native{v['native_seconds']:.6f}"for v in a['outcomes'])
    unresolved=not a['strict_gate']or any(v['status']=='UNKNOWN'for v in a['outcomes'])
    row=['N898','Root passive-partner first-divergence channels for full-domain nonce37','UNRESOLVED'if unresolved else'OBSERVED',
        'NEW exactcommonroot/nonceH distinct/full0..82 thenbody0..36 swapD/rightS: eligibleliteralbodyprefix excludesownH andstopsfirstCTdiff; firstINPUTmismatch iff firstinitialpassivepartnerPi/Pj occurrence; laterCURRENTresync allowed. Pi=root[noncehead+D], 7bitproxies/exactcardtests/prefixOR/conditionalheadEQandfirstNEQ. BareN869physicalprefix BYTEUNCHANGED/noordinaryclauses. Complete4195n5/7/9configs262076canonical/524152stationaryphysicalprefixreplays incl35098resync;15480tinyroots+SATprojections12/624/600paircases and48HEADERdouble/0BODYdouble PASS. Known83sharp27PREFIX(not1036) preserved. Newfull898000nonce37..45/bodyK37D36S1 actual54opening/all83bodylabels37heads/noBODYdoubles/fullknown+EVERYclause1037states BEFOREfit. Source shared openings NO-HITonly; exceptions checkedtiny/83prefix notfullrecovery. Native tinySATUNSATSAT then16Kissat4PainlessHorde12CPU24GiB600soft660outer: '+detail+'. StrictkeyAND1036heads gate='+str(a['strict_gate'])+' actual_run='+str(a['actual_run'])+'. Fullindependentroot-source-clause-state-native-hash auditPASS/no retries/resampling/budgetextension/causalspeedup. OldN869UNKNOWNandordinarycoverageunchanged. UNKNOWNnotnegative/nativeUNSATnotcheckedproof/nohistoricPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json')+';TheoremSHA256='+sha(HERE/'THEOREM.md'),
        'experiments/naugam_nonce_causal/RESULTS.md',
        'Analyze actualSAT if present; otherwise different calibrated inference or separately justified scope. No unchangedlongerS1nonce retry, alwaysNEQafterhit, restartonlatermatchingislands, ownnonce-label overextension, sourceNO-HITgateasall-keyreliability or UNKNOWNasexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,content in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(content);os.replace(staged,target)
    record=dict(id='N898',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
