import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
    cases={r['tag']:r for r in audit['outcomes']};actual=cases['actual'];control=cases['control']
    table='\n'.join(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f}s |"for r in audit['outcomes'])
    meaning=('Actual native UNSAT is scoped evidence, without an independently checked proof.'if actual['status']=='UNSATISFIABLE'else
        'Actual SAT provides a frozen full physical compatibility witness, not historical-key/plaintext identification.'if actual['status']=='SATISFIABLE'else
        'Actual UNKNOWN leaves this setting unresolved and is not an exclusion.')
    calibration=('Control physically replays all1036; source root/input identity is diagnostic, not assumed unique.'if control['status']=='SATISFIABLE'else
        'Control UNKNOWN remains unresolved recovery calibration, never a passed gate.')
    report=f'''# Nested whole-input-word channels at next D28/rightS13/K41

N890 implements N889's proved nested-core consequence on the original
83-card Naugam/commonroot/ordinaryraw0/fixedfront0..40/universalnodouble
delta41 model. No nonce, gauge, unknown read set, cribs, language, key hints
or imposed plaintext word. All prior N887/N888physical and opening clauses
remain unchanged. This is a new UNRUN parameter; earlier results are intact.

For the six panels sharing raw[1:6)=[66,5,49,75,54], free common-head vectors
and free panelalive flags encode nested survivors. Everyone alive initially;
each new shared CTlabel after the first allows at most one death, repeats
allow none. An alive panel uses that step's common head. Thus counts at
least6,5,4,3,2 share the ENTIRE corresponding word; no pair is preselected.
The same extracted block occurs in actual and control. New459vars1997clauses
on unchanged703072/3373957prior =>703531vars3375954clauses.

| Full1036 case | Native result | Native resolution |
|---|---|---:|
{table}

{meaning}
{calibration}

New frozen control890000 matches actual first54cells, not every repeat/null.
Constructor uses root-origin token boards: headerlabels at0..8, then the
first legal common unused token at each grouped desired CT for raw1..5.
Remaining labels shuffled once and sameRNG random continuation heads. No
resampling/repair/source selection after evaluation. All83/no doubles/full
lengths/prefixpaths/same nested block checked. Source construction is from
the exposed actual opening, not blind historical prediction or true key.
Independent stationary-token regeneration reproduces root/words/trace exactly.
Every known augmented clause and1037states pass BEFOREANYnative fitting.
Native mounts contain only read-only CNFs; truth/root/words/aux stay outside.

Preservation: all31440tiny physical permutations match complete projected
SAT root sets. Includes two explicit p7length-five alternating CTloops,
uniform and outlier, so repeated-label no-new-death is exercised. All512
abstract binary headarrays agree with a full optional-subset oracle; rotating
column majorities without common whole word reject. All10N87583K37opening
witnesses still pass. Additional267220N889finite known auxiliary witnesses
are producer semantic checks, not267220independent full-CNF/native recoveries.
Audit independently reconstructs EVERYprior/new clause and checks source,
tinysets/pureoracle/known-returnedphysical/stationary/nativeworkerterminal/
hashes. Generic prior clauses reused with exact byte preservation.

An initial abstract oracle omitted voluntary drops of matching panels. The
encoding correctly allowed them; corrected BEFOREfullsourcefitting and all
tests rerun. Example[000,000,001] with sharedCT[10,11,10] is existentially
allowed by dropping panel3 at new11. Initial script and correction record
retained. Cipher/CNF/source/seed/budgets unchanged. N889physical maximal-core
checks remain valid; arbitrary abstract arrays require optional subsets.

N88783exactrecovery is prior foundation; N888controlUNKNOWN is not called
passed. After all semantic certificates and native tinySAT/UNSAT/SAT10/30,
actual/control each16Kissat4/Horde/defaults12CPU24GiB600soft660outer ran
concurrently, total24CPU48GiB onverified24CPU/~64GiBVM. No retries/seed/settings
sweep/warmstart/time extension. Real conflicts/propagations for all16workers;
terminal/noOOM/guard/image/readonly checks in audit. No isolated speedup claim
against earlier cases: parameter and source structure changed.

Coverage now {coverage['actual_status_counts']};{len(coverage['remaining_order'])}UNRUN,
next{coverage['remaining_order'][0]if coverage['remaining_order']else None}. UNKNOWN
attempts remain listed separately. This maximum41slice does not cover every
smaller37-input/nonextendable set or alternative nonce/reset model. All1036
actual cells fit/all dataexposed/noholdout/pvalue/establishedPTkeylanguage/
mechanism/solution. Raw0-based/headerinclusive/halfopen. Exactinput/key/CNF/
code/source/image/log hashes in result/manifest/audit.

Commands: uv.exe run --no-project python -B experiments/naugam_core_s13/run.py
and uv.exe run --no-project python -B experiments/naugam_core_s13/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N889,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    detail='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    row=['N890','Nested whole-input-word core SAT channels at next unrun D28S13','UNRESOLVED'if actual['status']=='UNKNOWN'else'OBSERVED',
        'NEWN889nestedalive/commonheads: allalive raw1, <=1newdeath/newsharedCTlabel, NONEonrepeat, alive=>entireheadwordmatch/nonempty. Actual/control sameB6raw1:6block6/5/4/3/2survivors; no namedpair/PTpolicy. Original83D28rightS13K41/commonroot/ordinaryraw0/univnodouble/nohint/gauge/nonce/unknownR. BytecopiedN887/N888priorALLvarsopsclausesstates PREFIX+459vars1997clauses=703531/3375954.31440tinyroots completeSATsets/two5cell-loopfixtures/512abstractoptional-subsetarrays/10old83prefixwitnessesPASS;267220aux semanticchecks PRODUCERonly. Initialabstractoracleomittedvoluntarymatchingdrops correctedBEFOREfullnative/modelunchanged/initialretained. Newseed890000root-tokensfirst-common-unused matchesactual54/all83/no doubles/full1036/sameblock once/noreselection; allknownclauses1037states BEFOREfit; readonlyCNFonly. N88783exactfoundation/N888UNKNOWNpreserved.16Kissat4Horde12CPU24GiB600soft660outerpair aftertinySATUNSATSAT: '+detail+'. IndependentEVERYprior-newclause/rootsets/purebitmask/source-stationarytokenRNG/known-returnedstates/nativeworkers-hash auditPASS. Coverage'+str(coverage['actual_status_counts'])+'. NativeUNSATnotcheckedproof/UNKNOWNnotnegative/nohistoricalPTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_core_s13/RESULTS.md',
        'ActualSAT analyzefrozencompatibility; else nextunrunD27S14 or distinct justified inference. No unchangedS13retry/namedpair/independentcolumnmajorities/nonce-middleisomorph extension, control54matchasstatisticalnull, timingasspeedup, or max41asall37coverage.']
    text=io.StringIO(newline='');csv.writer(text,lineterminator='\r\n').writerow(row)
    new=old+text.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    reg=dict(id='N890',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(reg,indent=2)+'\n');print(json.dumps(reg))
if __name__=='__main__':main()
