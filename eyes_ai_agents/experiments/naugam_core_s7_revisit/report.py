import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    for p,v in audit['hashes'].items():assert sha(ROOT/p)==v,p
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f} |"for r in audit['outcomes'])
    report=f'''# S7 revisit using proved opening and nested-word constraints

N892 tests the original Naugam model at 83 cards, D=34, right S=7,
K=41: emit deck[h], swap h with h+D modulo83, rotate right7.
All nine panels reset to one arbitrary deck before their ordinary raw0
input. All1036 cells are fitted. No plaintext ties, crib, language,
nonce, fixed key hints or unknown read window are imposed.

| Case | Native result | Native seconds |
|---|---|---:|
{table}

UNKNOWN means unresolved. Native UNSAT is scoped solver evidence without
an independently checked proof. A planted-control UNKNOWN is not successful
key recovery. SAT witnesses are checked against every clause and physically
replayed; compatibility alone would not identify the historical cipher.

The earlier N880 S7 actual/control UNKNOWN results remain preserved. This
is a justified encoding change, not an unchanged retry: byte-identical
N890/N891 opening and nested whole-head-word channels replace N880's
redundant root-matrix/origin channels. Every original physical variable,
operation, state and first3372038 clauses is unchanged, checked bytewise.
The full new formulas contain703531 variables and3375954 clauses.
The new constraints are model-conditional consequences, not assumed
plaintext alignments or independent ciphertext observations.

One new seeded control892000 uses the frozen first-common-unused-token
constructor, matching the actual54 opening cells and full panel lengths,
all83 symbols and no doubles. Remaining key labels are shuffled once and
tails drawn once; no resampling. Its full known certificate was checked
before native fitting. Independent stationary-token regeneration matches
the complete key, inputs and construction. This differs from N880's old
827000 control; timing is not an isolated encoding-speed comparison.

Both cases used pinned Painless with16 Kissat4 workers and Horde sharing,
12CPU/24GiB each,600s soft/660s outer, concurrently. Native tiny SAT/UNSAT/SAT
checks passed. Independent audit checks every old/new clause, source and
returned states, hashes, worker search counters, mounts, limits and terminal
conditions. Unchanged31440 tiny-root and512 abstract-head checks are reused
by hash. N890 full83 exact recovery is the previous capability foundation;
it does not guarantee recovery on this new control. No restart or budget
increase was used.

Current slice coverage: {coverage['actual_status_counts']};
{len(coverage['remaining_order'])} parameter cases remain unrun. The old S7
attempt remains a separate historical record. This normalized K41 slice
does not cover all K37/nonextendable read sets or alternative reset models.
All data were exposed; no held-out prediction, p-value, recovered plaintext,
language, historical key or solution is claimed. Coordinates raw0-based,
header-inclusive, half-open.

Reproduce with run.py, then check.py, coverage.py and report.py in this
directory. Native runs must not be restarted over existing results.
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();manifest=pins.read_bytes()
    assert old.splitlines()[-1].startswith(b'N891,')and not(HERE/'registration.json').exists()
    match=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert match and match.group(1).decode()==hashlib.sha256(old).hexdigest()
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    unresolved=any(r['tag']=='actual'and r['status']=='UNKNOWN'for r in audit['outcomes'])
    row=['N892','Justified S7 revisit with proved opening and nested-word propagation','UNRESOLVED'if unresolved else'OBSERVED',
        'SAME83D34rightS7K41/commonroot BEFOREraw0/all1036ordinary/no PTties crib nonce hints unknownR. N880 UNKNOWN retained; BYTEIDENTICAL N890encoder adds proved opening+nested channels, omits old redundant matrix/origin cuts. ALL3372038physical clauses/vars/ops/1037states byte-identical. New703531vars3375954clauses.31440tinyroots/512arrays reusedhash; native tinySATUNSATSAT. Newseed892000actual54opening/full83/no doubles/fullknown certificate BEFOREfit; independentstationary source/allformula/state/nativeworker/hash auditPASS. Each16Kissat4Painless/Horde12CPU24GiB600soft660outer: '+detail+'. Old827000source differs/noisolatedspeedup. Coverage'+str(coverage['actual_status_counts'])+'. NativeUNSATnotcheckedproof; UNKNOWNnotexclusion/controlUNKNOWNnotpassedgate. No historicalkey plaintext language solution. AuditSHA256='+sha(HERE/'audit.json'),
        'experiments/naugam_core_s7_revisit/RESULTS.md',
        'Analyze actualSAT if present; otherwise genuinely different justified inference or unrun scope. No unchangedS7retry, oldUNKNOWNerasure, sliceasallK37, nativeUNSATasformalproof or controlUNKNOWNasrecovery.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row)
    new=old+stream.getvalue().encode();newhash=hashlib.sha256(new).hexdigest();newpins=manifest[:match.start(1)]+newhash.encode()+manifest[match.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==old and pins.read_bytes()==manifest
    for target,data in [(ledger,new),(pins,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    record=dict(id='N892',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(old).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
