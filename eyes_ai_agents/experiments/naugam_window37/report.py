import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());result=json.loads((HERE/'result.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    source=json.loads((HERE/'source.json').read_bytes());assert source['parameter']==[83,36,1,37]and source['seed']==894000
    hashes=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),source_file_sha256=sha(HERE/'source.json'),key_sha256=digest(source['key']),
        input_words_sha256=digest(source['words']),ciphertext_rows_sha256=digest(source['rows']),coordinates='zero-based/header-inclusive/half-open',actual_exposed=True)
    (HERE/'input_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
    control=next(r for r in audit['outcomes']if r['tag']=='control');actual=next((r for r in audit['outcomes']if r['tag']=='actual'),None)
    scope=dict(model='original front37/delta37 common-root ordinary-raw0 Naugam',selected=dict(d=36,s=1,k=37),
        control_status=control['status'],strict_recovery_gate=audit['strict_gate'],actual_status=actual['status']if actual else'UNRUN',
        necessary_screen_open_records=65,other_native_unrun_in_this_protocol=64,old_K41_coverage_unchanged=True,
        evidence='experiments/naugam_window37/RESULTS.md',proof_checked=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'audit.json',HERE/'result.json',HERE/'scope_inventory.json']})
    (HERE/'scope_result.json').write_text(json.dumps(scope,indent=2)+'\n')
    if actual is not None and actual['status']=='SATISFIABLE':
        rec=next(r for r in result['outcomes']if r['tag']=='actual');physical=rec['validation']['physical']
        witness=dict(parameter=[83,36,1,37],key=physical['key'],input_heads=physical['inputs'],corpus_sha256=hashes['corpus_sha256'],
            key_sha256=digest(physical['key']),heads_sha256=digest(physical['inputs']),historical_key_or_plaintext_established=False)
        (HERE/'actual_witness.json').write_text(json.dumps(witness,indent=2)+'\n')
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f} |"for r in audit['outcomes'])
    if actual is None:table+='\n| actual | UNRUN (recovery gate not passed) | — |'
    report=f'''# Original37-position window: first ordered recovery case

N894 tests83cards,D36,right rotationS1,K37. To encode h in0..36, emit
deck[h], swap h with(h+36)%83, rotate the full deck right1. All panels
reset to one arbitrary deck BEFORE ordinary raw0. No crib/PT equalities,
language, unknown mask, nonce, gauge or key hints. Inversion locates each
output card, requires its position<37, then applies the same update.

This is a distinct simple scope from the recent41-position scan. With
delta37, R=0..36 is independent; R union(R+37)union(R-37) covers all83.
Therefore no slot can be added for this update and it cannot extend41.
N864's maximum41 normalization must not be transferred to this case.
Neither K37 nor universal no-doubles is established for the historical
cipher. This one normalized front-window case is not all37-input models.

N500's hash-verified raw0/no-word-ties necessary screen has65 open delta37
records. Frozen ordering ascending(S,D) selects D36S1 first. Those records
are not compatible full keys. No next parameter or seed was tried here.

| Full1036 case | Native result | Native seconds |
|---|---|---:|
{table}

Strict planted recovery gate: {audit['strict_gate']}; actual run:
{audit['actual_run']}. Both exact source key and all1036 source input heads
must match, with full CNF and physical replay, before the actual run. A
different compatible synthetic key does not pass this frozen gate.
UNKNOWN is unresolved; actualUNRUN is not negative evidence. Any native
UNSAT is scoped solver evidence without an independently checked proof.
A SAT witness is conditional compatibility, not established historical
key/plaintext or a solved puzzle.

Same BYTE-IDENTICAL N893physical/opening/nested/maximal encoder/oracle.
Only the source constructor's scope assertion changes from K41/delta41 to
K37/delta37; its rule is unchanged. Source894000 uses the first common
unused root token for each desired opening output, matches actual54cells,
shuffles remaining key labels once and draws tails once. No resampling,
repair, seed selection or language mapping. All83 output labels occur,
full lengths match and there are no doubles. Independent stationary-token
regeneration reproduces the entire source key, input words and choices.

Full control formula637179vars3073966clauses1037states. Every known clause
and state, plus every physical/opening/nested/maximal formula clause, was
checked BEFORE native fitting. Independent audit repeats the clause and
physical/stationary checks, native image/options/mount/worker/search/
terminal/resource records and input/key/word/source/CNF/log hashes.
Only CNFs are mounted read-only into Painless; truth remains outside.

Two new maximal-but-smaller n9D2S1K3 fixtures exhaustively enumerate all
725760 roots, positive versus adjacent-double negative; SAT-projected key
sets match independent stationary enumeration. Their valid key counts3
and0 also match the producer. Unchanged N89331440tiny-root/512abstract-array
checks reused by hash, not new discoveries. Native tinySAT/UNSAT/SAT pass.

Pinned Painless16Kissat4/Horde/defaults12CPU24GiB600soft660outer, one control
and conditional one actual run, sequential. No retry, warmstart, extended
budget or seed/settings sweep. All16 full workers searched. Different
parameter/source/window and scheduling preclude an isolated speedup claim.
Prior N893UNKNOWN remains valid; it was not a passed recovery gate.

Full actual1036 loaded as sole analysis corpus; all data exposed, no blind
holdout, prediction or p-value. Control matches exposed54opening/lengths/
all83/no doubles, not all repeats or a statistical null. Old41-slice
coverage unchanged. scope_result.json records this separate37-case status;
64 other necessary-screen survivors remain unrun in this protocol.
Exact corpus/key/input/ciphertext hashes in input_hashes.json. Coordinates
zero-based/header-inclusive/half-open. No established language or solution.

Commands: uv.exe run --no-project --with python-sat==1.9.dev22 python -B
experiments/naugam_window37/preflight.py, run.py, check.py, then report.py.
Existing terminal records must not be overwritten or silently restarted.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N893,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    unresolved=not audit['strict_gate']or any(r['status']=='UNKNOWN'for r in audit['outcomes'])
    row=['N894','First ordered original front37 delta37 Naugam full83 recovery gate','UNRESOLVED'if unresolved else'OBSERVED',
        'NEW83D36rightS1K37/commonroot BEFOREordinaryraw0/full1036/no PTties crib nonce unknownR gauge hints. Front37 independentMAXIMAL underdelta37 cannotextend41, notcoveredbyrecentK41normalization. Firstof65N500necessary-open sortedS,D; notkeys/notallK37. BYTEIDENTICALN893physical+opening+nested+maximal encoder/oracle; sourceassertonlyK37delta37 generalized. Source894000samecommon-unused-token rule actual54opening/all83/no doubles/fullknown637179vars3073966clauses1037states BEFOREnative; independentstationaryregeneration/everyformula clause audit. New2*9!=725760roots/3and0SATprojectedkeys PASS; unchanged31440roots512arrays reusedhash. Native tinySATUNSATSAT then16Kissat4PainlessHorde12CPU24GiB600soft660outer onecontrol/conditionalactual: '+detail+'. StrictkeyANDallheads gate='+str(audit['strict_gate'])+' actual_run='+str(audit['actual_run'])+'. No retries/resampling/settings/timeincrease; oldK41coverageunchanged/64other37necessarysurvivorsUNRUN. Fullindependentstates-source-hash-native16workerterminal auditPASS. UNKNOWNnotnegative/actualUNRUNnotfit/nativeUNSATnotcheckedproof/nohistoricalPTkeylanguage solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_window37/RESULTS.md',
        'Analyze frozen actualSAT if present. Otherwise use different identifying inference or separately justified tested scope; no unchangedlongerD36S1retry, K41negativesasthis37case, necessarysurvivorsaskeys, suppliedcertificateasunknownrecovery or UNKNOWNasexclusion.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row);after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N894',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
