import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes());assert a['status']=='PASS'
    for name,h in a['hashes'].items():assert sha(ROOT/name)==h,name
    proof=json.loads((HERE/'obstruction.json').read_bytes());assert proof['status']=='VERIFIED_OBSTRUCTION'and proof['forced_next_head']==51
    assert proof['checker_sha256']==sha(HERE/'obstruction.py')and proof['corpus_sha256']==sha(ROOT/'data/corpus.json')and proof['schema_sha256']==sha(HERE/'actual_schema.json')
    control=next(v for v in a['outcomes']if v['tag']=='control');actual=next((v for v in a['outcomes']if v['tag']=='actual'),None)
    table='\n'.join(f"| {v['tag']} | {v['status']} | {v['native_seconds']:.6f} | {v['workers_with_conflicts']} |"for v in a['outcomes'])
    if actual is None:table+='\n| actual | UNRUN: recovery gate not passed | — | — |'
    sizes='\n'.join(f"| {v['tag']} | {v['variables']} | {v['base_clauses']} | {v['clauses']} | {v['known_inputs']} | {v['derived_root_bindings']} |"for v in a['formulas'])
    if actual and actual['status']=='SATISFIABLE':
        p=next(v for v in r['outcomes']if v['tag']=='actual')['validation']['physical'];raw=json.loads((ROOT/'data/corpus.json').read_bytes())
        witness=dict(parameter=[83,49,72,38],key=p['key'],heads=p['inputs'],corpus_sha256=sha(ROOT/'data/corpus.json'),historical_solution_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
        chart='abcdefghijklmnopqrstuvwxyz.,!? ';text=[]
        for name,word in zip(raw['names'],p['inputs']):text.append(name+'\n'+''.join(chart[h]if h<len(chart)else f'<{h}>'for h in word[1:]))
        (HERE/'actual_conditional_reading.txt').write_text('Conditional chart interpretation; heads31..37 unidentified. Not established plaintext.\n\n'+'\n\n'.join(text)+'\n')
    scope=dict(parameter=[83,49,72,38],A3_hypothesis='this is the ',B6_hypothesis='the ',
               selected_after_N904_target_prefix_screen=True,control_status=control['status'],actual_status=actual['status']if actual else'UNRUN',strict_gate=a['strict_gate'],
               covered_window_widths_if_negative=[31,32,33,34,35,36,37,38],no_general_cipher_or_English_exclusion=True,
               all_other_parameter_scopes_unchanged=True,audit_sha256=sha(HERE/'audit.json'))
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    report=f'''# Full-message extension of one conditional opening candidate

This NEWconditional scope was selected AFTER the N904target prefix screen:
83cards,D49,RIGHTS72,body read window[0,38),public first headANY0..82,
one common initial deck. A3raw[1:13)headword
[19,7,8,18,30,8,18,30,19,7,4,30], interpreted as `this is the `;
B6raw[1:5)[19,7,4,30], interpreted as `the `. These are HYPOTHESES,
not recovered plaintext or ciphertext observations. No other PTties applied.

K38 generalizes the listed31-symbol alphabet: all widths31..38with these
used-head meanings are covered. Delta=(49+72)%83=38 guarantees no doubles
for these widths. It is a proposed explanation, not an established reason
for the actual no-doubles observation. Sevenextra heads31..37are UNIDENTIFIED.
Do not silently assign digits, punctuation or language to those slots.

| Case | Native result | Native seconds | Workers with conflicts |
|---|---|---:|---:|
{table}

Exact source key AND all1036input heads recovery gate:{a['strict_gate']}.
Actual native run:{a['actual_run']}. UNKNOWN/different compatible source key
does not pass that gate. An UNRUN actual formula is not a target negative.
Native UNSAT would be scoped evidence without a checked proof, not a cipher,
English-language, nonce-role, allalphabet or allparameter exclusion. A SAT
fit would still need meaningful plaintext/prediction for a solution claim.

A DIRECT physical contradiction independently confirms the target negative:
E1raw4and raw13are BOTHcard62. The guessed input at raw4is18. Fixed updates
at raw[4:13), heads[18,30,8,18,30,19,7,4,30], put that card at position51
before raw13. The next read requires head51, outside[0,38). A separate
single-card recurrence AND explicit83-card array replay agree at every
step (obstruction.json). No root key, nonce assumption, B6guess, other panel
or SAT proof is needed for this contradiction once those inputs/update
semantics are assumed. It would require K>=52, incompatible with delta38's
universal-no-doubles K<=38. This is a conditional exclusion of that word/
head/update combination, not of English or the general cipher family.

| Formula | Variables | Original core clauses | Total clauses | Guessed inputs | Derived root positions |
|---|---:|---:|---:|---:|---:|
{sizes}

The full generic standalone N902physical/causal/partner-uniqueness/short-
reference code is byte-identical. New units:60specified inputs and84bits
for12root positions derived from the SAMEguesses via N898's first-partner
theorem. No new variables/operations, target nonce-position hints, arbitrary
root completions, long reference paths or additional language constraints.
The actual initial deck remains arbitrary apart from those conditional pins.

Tiny calibration checks EVERY25560root permutations of8fixtures against
the physical SAMEconditioned predicate and independent SAT-projected sets:
counts[24,0,1,2,18,600,120,0]. The last has deliberately contradictory
input units. Root pins independently derived with stationary origin slots;
all clauses/states/metadata reconstructed. Unconditioned old keysets are
not falsely expected to survive an explicitly imposed plaintext restriction.

One seed905000 source: N904profile5's12bodybindings and9chosen nonce slots
fixed SOURCEONLY; remaining62root labels uniformly shuffled ONCE. Known
source prefix matches all69actual specified nonce+body outputs. Shared
source opening structure matches all36actualpair LCPs; random safe distinct
sibling heads preserve those starts, fixed crib edges first. Unknown shared
source words/protected flags are NOT transferred as target assumptions.
Independent stationary source generator reconstructs root/random choice
sequence/ALL1036heads, then every physical and reference state and clause.
All83BODYlabels/38BODYheads/noBODYdoubles. No source repair/resampling.

Before native BOTHfull formulas' entire clauses/units/states reconstructed,
complete fullsource known assignment verified, and source trie/69knowncells/
all root/key/word/ciphertext hashes checked. Source certificate is not key
recovery. Initial tiny preflight passed a tuple to the inherited list-based
assignment extension and failed; fixed ONLY list(key) in preflight before
full source generation/native. Initial file/setup record retained; no model,
inputs, budget or source selection changed.

Pinned Painless/Kissat4Horde16workers/12CPU24GiB600soft660outer for control
and conditional actual. Native tiny SAT/UNSAT/resyncSAT10soft30outer smokes
passed. Observed control{control['native_seconds']:.6f}s, soft overrun
{max(0,control['native_seconds']-600):.6f}s. No external stop/OOM/retry/timer
extension/portfolio change; terminal state and all16worker conflicts audited.
Non-deterministic sharing prevents general performance/timing claims.

Full sole data/corpus.json1036 used; all actual data previously exposed.
This is retrospective conditional testing, no blind holdout or significance
from N904's selected profile. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Exact input/key/word/source/code/unit hashes in manifest.json/audit.json.
Coordinates raw0based/header-inclusive/half-open. Other parameter scopes
unchanged. No historic key, plaintext, language or solution established.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_content_full/preflight.py, run.py, check.py, report.py.
Keep terminal artifacts unchanged; do not replace a failed word hypothesis
and count the replacement as success.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N904,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{v['tag']} {v['status']} native{v['native_seconds']:.6f}"for v in a['outcomes'])
    row=['N905','Full conditional D49 S72 front38 extension of N904opening candidate','UNRESOLVED'if not a['strict_gate']or any(v['status']=='UNKNOWN'for v in a['outcomes'])else'OBSERVED',
         'NEWpostN904selected83D49RIGHTS72K38/full83publicfirst/commonroot/full1036; A3raw[1:13)guessedthis-is-the heads19,7,8,18,30,8,18,30,19,7,4,30; B6raw[1:5)guessedthe heads19,7,4,30. Only60headunits+84derivedrootbitunits/12positions viaN898; entireN902genericphysicalcausalunique-shortreference code bytecopy/no newvarsops/targetnoncepins. K38covers31..38forusedheadmap/7extraheadsUNIDENTIFIED, delta38nodouble. One905000source12body+9SOURCEONLYnoncebindings/free62labelshuffle; safe-sibling sharedtrie preserves36pairLCPs/actual69knowncells/all83bodylabels38heads/no doubles; fullsource/root/all1036inputs stationaryregen/allclausesstates before native. Complete25560conditionedtinyroots/SATprojectedsets[24,0,1,2,18,600,120,0]/contradictoryinputs/derivedpin checks. Tinysetup tuple->list preflightonly fix before fullsource/native; initial retained/modelunchanged. Native16Kissat4PainlessHorde12CPU24GiB600soft660outer smokesSATUNSATSAT then '+detail+'. ExactkeyAND1036heads gate='+str(a['strict_gate'])+' actualrun='+str(a['actual_run'])+'. Independent full final auditPASS. EXTRA physical one-card proof: E1raw4/raw13both62, guessedraw[4:13)heads force62to51next =>outsideK38/requiresK>=52, independent recurrence+83array agree; no root/nonce/B6/otherpanel premises needed. No retries/seedtimerwordchanges/UNRUNasnegative/UNKNOWNexclusion/nativecheckedproof/generalEnglishcipherexclusion/historicalPTkeylanguage solution. ObstructionSHA256='+sha(HERE/'obstruction.json')+' AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_content_full/RESULTS.md',
         'Inspect actualSAT if any with UNIDENTIFIED31..37chart slots; otherwise change identifying attack instead of unchanged run/expanded arbitrary phrase list. Conditional negative applies only this framed D/S/window/word map.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N905',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,
                previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
