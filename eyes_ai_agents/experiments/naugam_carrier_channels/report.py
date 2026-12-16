import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def main():
    audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value
    full=next((r for r in audit['outcomes']if r['tag']=='control'),None)
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f}s | {r['strict_gate_pass']} |"for r in audit['outcomes'])
    meaning=('The full83 strict gate passed: the returned model recovers the exact source root and all1036 inputs. This is a known-model capability example, not an actual Eyes key.'
        if full and full['strict_gate_pass']else
        'The full83 strict gate remains unresolved. No actual Eyes fit was run, and this does not exclude any cipher or parameter setting.'if full and full['status']=='UNKNOWN'else
        'The frozen recovery gate did not pass. Native outcome and any physical compatibility are separate from original-key recovery. No actual Eyes fit was run.')
    report=f'''# Root-origin carrier channels: semantic preservation and recovery gate

N883 appends N882 anchored carrier equations to the unchanged N880 physical
fixed-window encoder, root matrix and N878 origin inequalities. Original
emit deck[h], swap h/h+D, rotate rightS; common arbitrary root before raw0,
fixed front head window. No unknown read set, first-head gauge, plaintext
equalities, language, hints or nonce. Unit D only. Channels stop before each
panel's first repeat and include final-unseen-anchor cases.

All prior variables/operations/clauses/physical states remain as a prefix.
Every new variable and clause is independently reconstructed. Complete tiny
SAT root projections match physical enumeration of all16200 permutations;
known full small/83 control valuations satisfy every clause and physical
state BEFORE any native fitting. Independent physical/stationary replay and
first-exit carrier values agree. These establish encoding semantics, not
solver recovery. Small unit-D smoke SAT/UNSAT/SAT passes natively.

| Gate | Native result | Native resolution | Exact-root/all-input gate |
|---|---|---:|---|
{table}

{meaning}

Small29 is exposed848000,p29D12S2K14,261training and87reserved outputs;
strict gate requires exact root, every training input and all87reserve cells.
Full83 is exposed827000, reencrypted p83D34S7K41,all1036cells; strict gate
requires exact root/all1036inputs, with NO reserve/prediction claim. There
is no assertion of uniqueness; a different valid root would fail this
frozen identification gate without disproving the cipher.

Counts: small51185vars240762clauses vs prior48227/227310;17cachedcarriers,
19queries. Full793867vars3916591clauses vs prior723483/3566481;
106cachedcarriers114queries. All input/key/code/CNF/native-log/image hashes
are in result/manifest/audit. Actual sole corpus was loaded/hash-checked,
not fitted or truncated. All inputs and previous outcomes exposed.

Pinned N825Painless16Kissat4/Horde/defaults,16CPU32GiB,sequential;
tiny10/30,small120/180,full600soft660outer. Native mounts contain only CNFs,
read-only, never source keys or valuations. No restart/seed/settings sweep,
longer retry or imported learned clauses. Audit checks terminal workers,
real conflicts/propagations, resource limits and noOOM/outerguard. Native
UNKNOWN is not exclusion. Any UNSAT would be scoped native evidence without
an independently checked proof. One run does not establish causal speedup
over prior timings with different resource allocation/formulas.

Preflight fixture correction before native fitting: initial intended final-
unseen n5 word00000 actually repeated outputs; replaced with00224, verified
to emit01234. preflight_initial.json retained; final test includes all five
carrier prefixes. No native outcome or target data prompted the correction.

No historical key, plaintext, language, actual-model compatibility or puzzle
solution follows. Semantics passed; capability outcome above remains separate.
If full gate fails, a repeat of unchanged carrier-CNF is not justified by
these results. Any next actual fit requires a separately frozen protocol.

Commands: uv.exe run --no-project python -B experiments/naugam_carrier_channels/run.py
and uv.exe run --no-project python -B experiments/naugam_carrier_channels/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N882,') and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    outcomes='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f} strict={r['strict_gate_pass']}"for r in audit['outcomes'])
    row=['N883','Anchored root-origin carrier channels on unchanged fixed-window physical CNF',
        'OBSERVED'if full and full['strict_gate_pass']else'UNRESOLVED',
        'NEW N882carrier root[q]ifUNSEEN elsecarrier[q+D]/head[h-tS]==CTbeforeFIRSTrepeat only/unitD. Originalfixedfront/commonroot/ordinaryraw0/NOgauge/unknownR/PTties/hints. ALLN880varsopsclausesstates unchangedPREFIX.16200tinyroots completeSATvsphysicalsets inclS0/finalunseen/gaugePASS; independentALLold+newclauses/rootcounters/masks/carrieranchors/clockSIGN/fullknownandreturnedclauses-states/stationary/source/hashauditPASS. Exposed84800029train261reserve87 strictgate then exposed82700083D34S7K41full1036 strictroot-allheads/NOreserve. AllknownfullcertsBEFOREANYnativecall; actualunfit/full1036loaded. Same16Kissat4Horde16CPU32GiB120-600soft180-660outer sequential: '+outcomes+'. NoOOM/guard/retry. Initialsmallfinalunseenfixture correctedBEFOREnative/all5prefixes nowtested. Notcausalspeedup, knownvaluationsasrecovery, actualcompatibility/exclusion/PTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_carrier_channels/RESULTS.md',
        'If fullgatepasses separatelyfreezeactual/control fitting; otherwise different identifying inference or untestedparameter under justifiedcalibration. No unchangedlongercarrier-CNF/seedretry, afterrepeat extension, unanchoredfixedpoints, fullfitasheldoutforecast, or gatefailureasfamilyexclusion.']
    text=io.StringIO(newline='');csv.writer(text,lineterminator='\r\n').writerow(row)
    new=old+text.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    registration=dict(id='N883',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(registration,indent=2)+'\n');print(json.dumps(registration))
if __name__=='__main__':main()
