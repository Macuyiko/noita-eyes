import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()


def main():
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes())
    assert audit['status']=='PASS';table=[]
    for r in audit['outcomes']:
        table.append(f"| {r['kind']} | {r['status']} | {r['native_seconds']:.6f}s | {r['existence_check_pass']} |")
    cases={r['kind']:r for r in audit['outcomes']};actual=cases.get('actual');control=cases.get('control')
    if actual is None:meaning='Small strict recovery gate failed; no actual/fullcontrol native fitting occurred.'
    elif actual['status']=='UNSATISFIABLE':meaning='Actual native UNSAT at this fixed setting. No independently verified proof was produced; this is scoped native evidence, not a formal family exclusion.'
    elif actual['status']=='SATISFIABLE':meaning='An exact full1036 actual physical compatibility witness was returned and frozen. No named plaintext, language or historic-key identification follows automatically.'
    else:meaning='Actual UNKNOWN: this setting remains unresolved and is not excluded.'
    cal='Full control existence check PASSED.'if control and control['existence_check_pass']else'Full control existence calibration remains UNRESOLVED; it is not called passed.'
    report=f'''# Original fixed-window transfer: next D34/rightS7 case

N880 returns to the ORIGINAL community fixed-front-window model rather than
N879's broader unknown read-set model. p83,D34,rightS7,K41, common arbitrary
root reset BEFORE raw0, ALL1036 ordinary first-included cells, no PT ties/
crib/hints/language/nonce. First input remains UNKNOWN: fixing it to0 would
not be a valid symmetry with the fixed window0..40. No unknown-mask variables.

Exact byte-copied N862/N856 base encoder retains every variable, operation,
clause and full physical state as a prefix. Only redundant root card-position
bijection and N878 stationary-origin inequalities are appended. For heads
outside the fixed window the forbidden combination is already impossible,
so only hB=hA+(u-t)*S modulo83 inside0..40 adds a binary clause.

All11280 tiny root permutations, NOT anchored roots, match complete projected
SAT key sets. p5 allfive S/D pairs plus negatives,p7positive/negative. Positive
fixtures deliberately use nonzero first inputs and retain such keys, checking
the gauge boundary. Independent audit reconstructs ALL base and appended
clauses, matrix/counter links, exact head IDs/offset SIGN/domain filtering,
root sets, known/returned full states, and independent stationary replay.

Fixed-window source84800029-card strict gate: {audit['small']['status']},
{audit['small']['native_seconds']:.6f}s, exact root/all261heads/all87reserve
criterion={audit['small_strict_gate_pass']}. Source previously exposed, no
blind discovery or general speedup claim. The N862 fixed83 gate had already
passed; its model/base and tiny model sets are preserved by the new clauses.

Next UNRUN parameter is selected exactly from frozen N868 coverage (no redo
of S1..6/8/11): D34S7K41,delta41. Positive control reencrypts exposed827000's
SAMEroot/SAMEinputwords for this setting, all1036cells/all83labels/no doubles.
Full known clause/state extension checked BEFORE ANY native SAT fitting.
Native mount includes only read-only CNFs, never keys, words or valuations.

| Full1036 case | Native result | Resolution | Full physical existence check |
|---|---|---:|---|
'''+ '\n'.join(table)+f'''

{meaning}
{cal}

This full-fit existence screen has NO withheld target/source cells. A returned
control model must physically replay ALL1036 with legal heads; source key/head
identity is diagnostic, since uniqueness is not assumed. This is distinct from
the failed strict held-out recovery gates N857/N879, which remain unchanged.
The full control and actual pair run concurrently after the new strict29 gate,
using the already demonstrated N862 fixed-family83 gate plus exact preservation,
not assuming a future control result. UNKNOWN calibration remains explicit.

Painless16Kissat4.0.2/Horde/defaults each12CPU24GiB/600native660outer, total
24CPU48GiB on24CPU64GiB VM. Small gate120/180, native tiny10/30. No settings/
seed/budget sweep or retry. Worker counters and terminal/OOM/guard records
audited. Both actual/control receive identical settings and budgets. Controls
are capability examples, not repeat-matched statistical nulls/p-values or proof
of equal actual difficulty. Known complete valuations alone are not recovery.

Copied coverage now: {coverage['actual_status_counts']}. Remaining UNRUN={len(coverage['remaining_order'])}.
UNKNOWN attempts are stored separately, never treated as exclusions. This is
one maximum41 normalized class; arbitrary smaller37 read sets/other deltas,
different resets and nonce framing are outside this result. Other offsets
not fitted. Previous files and coverage remain untouched.

All actual/source data preexposed, raw0-based/header-inclusive/half-open;
sole full1036 corpus never silently truncated/substituted. No language/PT
meaning or solution claimed. Exact key/input/code/CNF/log/image/coverage hashes
in result/audit/coverage JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_fixed_origin_s7/check.py
```
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N879,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    outcome='; '.join(f"{r['kind']} {r['status']} native{r['native_seconds']:.6f} existencepass={r['existence_check_pass']}"for r in audit['outcomes'])
    writer.writerow(['N880','Original fixed-window transfer and next ordered D34S7 actual/control case','UNRESOLVED',
        'NEW actual S7 firstUNRUN fromN868 order, ORIGINALp83D34rightS7K41 fixedfront/commonroot BEFOREraw0/full1036/noPTties/hints/crib/language/nonce. NOunknownR/firstinput0gauge. ByteidenticalN862/N856base allvarsopsclausesstates prefix; appendedrootmatrix+N878originclauseswithrightdomainfilter.11280ALL tinyroots/completemodelsets inclpositiveNONZERO-first keys/nativeSATUNSATSAT PASS. Fixed29exposed848000 '+audit['small']['status']+f" native{audit['small']['native_seconds']:.6f} strictroot-all261heads-all87reservegate={audit['small_strict_gate_pass']}. FoundationN86283exactpass preserved, no rewrite of failedbroadgates. Exposed827000 SAMEkey/words reencrypthere/full83labels/no doubles, fullknownextensionBEFOREANYfit. Fullactual/control each16Kissat4Horde12CPU24GiB600soft660outer concurrent/total24CPU48GiB afterstrict29pass: "+outcome+
        '. Fullcontrol acceptscompletephysical1036SAT existence, keyidentitydiagnostic/no uniqueness orholdoutprediction; concurrentactual reliespriorN862gate+preservation notfuturecontrolpass. IndependentALLold+newclauses/matrix/counters/offset-sign/domain/alltinyroots/knownreturnedstates/stationary/source/caps/image/workersterminalhash auditPASS. NativeUNSATnotcheckedproof/UNKNOWNnotnegative; coverage'+str(coverage['actual_status_counts'])+'; '+str(len(coverage['remaining_order']))+'UNRUN. No generalranking/pvalue/PTkeylanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_fixed_origin_s7/RESULTS.md',
        'If actualSAT analyze frozen compatibility witness; otherwise consult copiedcoverage exact S7scope/calibration and next unrunD32S9. No unchangedS7 retry or prior-gauge inheritance, currentUNKNOWN calibrationaspassed, all-familyban/nativeUNSATasverifiedproof, or max41asall37deltas.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N880',outcome)


if __name__=='__main__':main()
