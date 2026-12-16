import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
    cases={r['tag']:r for r in audit['outcomes']};actual=cases['actual'];control=cases['control']
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f}s |"for r in audit['outcomes'])
    meaning=('Native actual UNSAT is scoped evidence without an independently checked proof.'if actual['status']=='UNSATISFIABLE'else
        'Actual SAT supplies a frozen full physical compatibility witness, not historical-key/plaintext identification.'if actual['status']=='SATISFIABLE'else
        'Actual UNKNOWN leaves this setting unresolved, not excluded.')
    calibration=('The control has a complete physically validated model; exact key/head identity is diagnostic.'if control['status']=='SATISFIABLE'else
        'Control UNKNOWN is unresolved calibration, never a passed recovery gate.')
    report=f'''# Next ordered original Naugam setting D29/rightS12/K41

N888 advances to N887coverage's firstUNRUN parameter; earlier negatives and
S7UNKNOWN are unchanged. Original83cards/common arbitrary root before raw0/
all1036ordinary cells, emit at h0..40/swap h,h+29/rotate right12. No PTties,
language, gauge, nonce, unknown read set or key hints. Universal no-doubles
delta41 remains a model premise, not proof about the historical cipher.

Byte-identical N887physical+opening encoder/oracle: original3372038clauses
unchanged plus1919N874/N875clauses/90aux variables, totals703072/3373957.
Shared second heads equal; at least8of9third heads equal, with at mostone
UNNAMED D/2Doffset exception. No arbitrary panel chosen, no fullisopolicy.
Immutable21360tiny-root/27abstracttuples/10N875prefix certificates reused
byhash; independent new full clause/source/known-returned replay auditPASS.

| Full1036 case | Native result | Native resolution |
|---|---|---:|
{table}

{meaning}
{calibration}

New fixed control888000 constructed once:66atroot71,5at59, actual first
labels at0..8, remaining labels shuffled once, sameRNG random heads after
[panelindex,0,0]. Exactactual27opening/all83/no doubles/lengths/prefixpaths
verified, not allactualrepeats or a statistical null. Both cases activate
the same9panel opening constraints. No resampling. All known augmented
clauses and1037states pass BEFOREANYnative fitting; truths outside CNF-only
readonly mounts. Source seed/key/words/rows independently reproduce.

N887same augmented physical model recovered full83control exactly; this is
the prior capability foundation, not an assumption the current control
passes. Native tinySAT/UNSAT/SAT10/30 first, then two16Kissat4/Horde/default
portfolios concurrent each12CPU24GiB600soft660outer, total24CPU48GiB on
verified24CPU/~64GiBVM. No retries/seed/settings/warmstart/time extension.
All16workers real search, terminal/limits/OOM/guard checks in audit. No
isolated performance comparison across changed parameters/sources.

Coverage: {coverage['actual_status_counts']};{len(coverage['remaining_order'])}UNRUN;
next{coverage['remaining_order'][0]if coverage['remaining_order']else None}.
UNKNOWN attempts retained separately. Maximum41normalized slice does not
cover all37-input/nonextendable read sets or free nonce/reset alternatives.
All1036actual cells fitted/noholdout/all dataexposed/zero-based headerinclusive
halfopen. No historicalkey/plaintext/language/mechanism/solution established.
Exact code/input/key/CNF/image/log hashes in result/manifest/audit.

Commands: uv.exe run --no-project python -B experiments/naugam_opening_s12/run.py
and uv.exe run --no-project python -B experiments/naugam_opening_s12/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N887,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    row=['N888','Next ordered D29S12 original fixed-window setting with validated opening channels','UNRESOLVED'if actual['status']=='UNKNOWN'else'OBSERVED',
        'NEWfirstUNRUNfromN887coverage D29rightS12K41/commonroot BEFOREraw0/all1036ordinary/noPTties/gauge/nonce/hints. ByteidenticalN887core+N874equalraw1/N875>=8raw2sameunnamedD/2Doutlier; alloldphysicalclauses preserved;703072vars3373957clauses. Immutable21360tinyroots/27abstract/10N875prefixwitness certs reusedhash; newFULLold+newclause/known-returnedphysical-stationary/sourceRNG/nativeworkerterminal auditPASS. NEWcontrol888000actual27opening/all83/no doubles/lengths once/seedfrozen/noreselection; allknownclauses1037statesBEFOREnative. N887full83exactfoundation notcurrentpassassumption. Native tinySATUNSATSAT then16Kissat4Horde12CPU24GiB600soft660outer pair: '+detail+'. Coverage'+str(coverage['actual_status_counts'])+'; nativeUNSATnotcheckedproof/controlUNKNOWNnotrecovery/UNKNOWNnotexclusion. No isolatedspeedup/null/holdout/PTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_opening_s12/RESULTS.md',
        'ActualSAT analyze frozen compatibility; otherwise nextunrunD28S13 or independently proved stronger whole-prefix channels with calibration. No unchangedS12retry, namedoutlier/fullisopolicy, controlopeningmatchasmatchednull, nativeUNSATasformalproof, or max41asall37coverage.']
    text=io.StringIO(newline='');csv.writer(text,lineterminator='\r\n').writerow(row)
    new=old+text.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    reg=dict(id='N888',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(reg,indent=2)+'\n');print(json.dumps(reg))
if __name__=='__main__':main()
