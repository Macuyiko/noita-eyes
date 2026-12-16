import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    cases={r['kind']:r for r in audit['cases']};actual=cases['actual'];control=cases['control']
    table='\n'.join(f"| {r['kind']} | {r['status']} | {float(r['native_seconds'][0]):.6f}s |"for r in audit['cases'])
    if actual['status']=='UNSATISFIABLE':meaning='Actual native UNSAT is scoped evidence against this fixed setting. There is no independently checked proof, hence no formal exclusion.'
    elif actual['status']=='SATISFIABLE':meaning='Actual SAT supplies a full physical compatibility witness. It does not identify historical plaintext/key/language. Analyze the frozen witness separately.'
    else:meaning='Actual UNKNOWN leaves this fixed setting unresolved. It is not an exclusion.'
    calibration=('Control returned a complete physical model; root/head identity is diagnostic, not assumed unique.'if control['status']=='SATISFIABLE'else
        'Control UNKNOWN remains unresolved calibration. No recovered control or general capability pass is claimed for this setting.')
    report=f'''# Next original fixed-window setting: D32/rightS9/K41

N886 resumes N880's frozen remaining order, without redoing S7 or changing
its UNKNOWN. Full1036ordinary first-included cells, common arbitrary root,
emit deck[h]/swap h,h+32/rotate right9, head0..40. No plaintext equalities,
nonce, unknown read set, first-head gauge, language, key hints or fixed order.

Byte-identical N862/N868 original fixed-slot encoder/oracle; no later
root/carrier/nogood channels. Existing N86283-card exact recovery and the
1200tiny-root exact checks are the foundation. This does not relabel the
failed N883..885 gates as passed or establish their new methods as useful.

| Full1036 input | Native result | Native resolution |
|---|---|---:|
{table}

{meaning}
{calibration}

The known control reencrypts exposed827000's exact original root/words at
this NEW setting. All83labels/no doubles/full panel lengths and ciphertext
prefix paths match the prescribed structure. Before ANY native fitting,
all3372038known clauses and1037complete physical states checked; subsequent
independent physical/stationary replays agree. Truth/key/head/schema never
enter the read-only CNF-only native mount. These are capability controls,
not statistical nulls preserving every actual repeat.

Actual/control each702982vars3372038clauses1037states, run concurrently
under pinned N825Painless16Kissat4/Horde/defaults,12CPU24GiB each,
600native soft660outer;total24CPU48GiB on verified24CPU/~64GiB VM. Native
container naming prefix was copied from N868; tags s9_actual/s9_control
are new, distinct and checked absent before launch. This is not an N868
target rerun. Full log/worker counters/resource/terminal records retained.
No restart/seed/settings sweep/warmstart/budget extension. Every16workers
has actual conflicts/propagations. Audit records OOM/outerguard explicitly.

Coverage now {coverage['actual_status_counts']}; remainingUNRUN
{len(coverage['remaining_order'])}. Unknown attempts remain listed separately.
Next unrun is {coverage['remaining_order'][0]if coverage['remaining_order']else None}.
This maximum41normalized slice is not all37-input/nonextendable models;
universal no-doubles/readwindow/reset assumptions remain hypotheses.

All data previously exposed, full fit/no holdout/prediction/p-value. No
historical key/plaintext/language/solution. Full source/input/key/CNF/code/
image/log hashes in result/audit; zero-based/header-inclusive/half-open.
Commands: uv.exe run --no-project python -B experiments/naugam_scan_s9/run.py
and uv.exe run --no-project python -B experiments/naugam_scan_s9/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N885,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    detail='; '.join(f"{r['kind']} {r['status']} native{float(r['native_seconds'][0]):.6f}"for r in audit['cases'])
    row=['N886','Next ordered original fixed-window full Eyes/control parameter D32S9K41',
        'UNRESOLVED'if actual['status']=='UNKNOWN'else'OBSERVED',
        'NEWactualparameterfirstUNRUN fromN880coverage/noS7retry. Originalp83D32rightS9K41 commonroot BEFOREraw0/full1036/noPTties/gauge/nonce/hints/language. ByteidenticalN862/N868fixedslot/NOlaterrootcarrierlearningchannels; priorN862full83pass+1200tinyroots foundation notnewgateclaim. Exposed827000SAMEroot/words reencryptedfull83/no doubles/sameprefixpaths/allknown3372038clauses1037states BEFOREANYfit. Actual/control each702982vars3372038clauses16Kissat4Horde12CPU24GiB600soft660outer concurrent: '+detail+'. Independentfullknown/returnedclauses+states/physical-stationary/source/hash/nativeworkers-search-limits-terminal auditPASS; qualifiednativeUNSATnotcheckedproof/controlUNKNOWNnotrecovery. Coverage'+str(coverage['actual_status_counts'])+'; '+str(len(coverage['remaining_order']))+'UNRUN. No resampling/retry/seed-settingschange/holdout/pvalue/PTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_scan_s9/RESULTS.md',
        'If actualSAT analyze frozen fullphysicalwitness; else nextunrunD31S10 or different justifiedinference. No S9unchangedretry, UNKNOWNasnegative, nativeUNSATascheckedproof/all-familyban, controlUNKNOWNaspassedgate, or max41coverageasall37cases.']
    text=io.StringIO(newline='');csv.writer(text,lineterminator='\r\n').writerow(row)
    new=old+text.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    reg=dict(id='N886',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(reg,indent=2)+'\n');print(json.dumps(reg))
if __name__=='__main__':main()
