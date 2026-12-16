import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());coverage=json.loads((HERE/'coverage.json').read_bytes());assert audit['status']=='PASS'
    for p,value in audit['hashes'].items():assert sha((ROOT/p).read_bytes())==value,p
    table='\n'.join(f"| {r['parameter']['d']} / {r['parameter']['s']} | {r['kind']} | {r['status']} | {r['native_seconds']:.6f}s |"for r in audit['outcomes'])
    report=f'''# Next ordered original Naugam block: S14 and S15

N891 uses the BYTE-IDENTICAL N890physical+opening+nested-core encoder/oracle.
Original83cards/K41/head0..40/ordinaryraw0/common arbitrary root, emit then
swap h,h+D then rotate rightS,delta41. No PTties/crib/language/key hints/
gauge/nonce/unknownreadset. Universalnodoubles is a model premise.
N874/N875opening bounds and N889nested common-word survivors are unchanged.

First twoUNRUN parameters from N890coverage were D27S14,D26S15. No earlier
case was retried. Pairs run sequentially, actual/control concurrently within
each pair. Both full source/formula/known-clause/1037state certificates were
completed BEFOREANYnative fitting, even if later pair remained unused.

| D / rightS | Full1036 case | Native result | Native resolution |
|---|---|---|---:|
{table}

Native actual UNSAT is scoped solver evidence without a checked proof;
UNKNOWN is unresolved, never excluded. ControlSAT must physically replay
all1036; exact root/head identity is diagnostic, not assumed unique. A
controlUNKNOWN is unresolved recovery calibration, not a passed gate.
No formal family exclusion or historical-key/plaintext identification follows.

New sources891000/891001 use the same first-common-unused-root-token constructor
at their respective parameters, matching actual first54cells/all83labels/
no doubles/lengths/prefixpaths/same nestedblock. Remaining key shuffled once
and sameRNG random tails. No resampling/repair/seed selection. Independent
stationary-token construction reproduces every chosen root token/head, key,
word and ciphertext. These controls match that exposed opening, not every
actual repeat or natural plaintext/statistical null/blind forecast.

All formulas703531vars3375954clauses1037states. Independent auditor compares
EVERYold and appended clause in all four new formulas; verifies all full
known and returned assignments/decks by physical and stationary replay,
input/key/code/source/CNF/image/log hashes, actual workerIDs/conflicts/
propagations, read-only CNF-only mounts and terminal/resource/guard states.
Immutable31440tiny-root/512pure-array/10old83prefix/267220produceraux records
reused by hash with unchanged encoder, not rerun as fresh discoveries.
Three copied native tinySAT/UNSAT/SAT fixtures still pass. Source truths
are outside native mounts; no source key or word supplied to solver.

Each pinnedN825Painless16Kissat4/Horde/default process12CPU24GiB600soft660outer;
pairtotal24CPU48GiB onverified24CPU/~64GiBVM. No retries, seed/settings sweep,
warmstarts or time extensions. At most two pairs; later pair starts after
earlier pair is terminal. Stop before later pair if earlier actualSAT.
N890full83exact control is the prior capability foundation, not a guarantee
these new controls recover. No isolated cross-parameter speedup claim.

Updated actual coverage {coverage['actual_status_counts']}; remainingUNRUN
{len(coverage['remaining_order'])}, next{coverage['remaining_order'][0]if coverage['remaining_order']else None}.
UNKNOWN attempts retained separately; maximum41normalized slice does not
cover every37-input/nonextendable read set or alternative reset/nonce model.
All1036actual cells fitted/all dataexposed/noholdout/pvalue/established
mechanism/PTkey/language/solution. Raw0-based/headerinclusive/halfopen.

Commands: uv.exe run --no-project python -B experiments/naugam_core_block14/run.py
and uv.exe run --no-project python -B experiments/naugam_core_block14/check.py
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b'N890,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
    detail='; '.join(f"S{r['parameter']['s']}{r['kind']} {r['status']} native{r['native_seconds']:.6f}"for r in audit['outcomes'])
    unresolved=any(r['kind']=='actual'and r['status']=='UNKNOWN'for r in audit['outcomes'])
    row=['N891','Next ordered original fixed-window nested-core Naugam block S14 S15','UNRESOLVED'if unresolved else'OBSERVED',
        'NEWfirst2UNRUNfromN890coverage D27S14/D26S15/K41/commonroot BEFOREraw0/all1036ordinary/noPTties/gauge/nonce/unknownR/hints. BYTEIDENTICALN890physical+opening+nestedcore/no newmodel/speedupclaim.31440tinyroots/512purearrays/10old83prefix/267220produceraux certs reusedhash. New891000/1controls sameparam-first-common-unused-token constructor/actual54opening/all83/no doubles/lengths/sameblock/one seed each/noreselection; ALLfourformulas703531vars3375954clauses and fullknown1037states BEFOREANYfit. Native tinySATUNSATSAT then pairS14 followedS15 onlyifno earlieractualSAT; each16Kissat4Horde12CPU24GiB600soft660outer: '+detail+'. IndependentEVERYnewprior-coreclause/allknown-returnedphysical-stationary/sourceRNG-token/input-key-CNF/log-image/16workerterminal auditPASS. Coverage'+str(coverage['actual_status_counts'])+'. NativeUNSATnotcheckedproof/UNKNOWNnotnegative/controlUNKNOWNnotpassedgate; no historicalPTkeylanguage/mechanism/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_core_block14/RESULTS.md',
        'Analyze frozenactualSAT ifpresent; otherwise nextUNRUN or justifiednew-inference S7revisit onlyafterinventory. No unchangedoldcase retry, countsasformalall-familyproof, positivecontrolasactualkey, timeasspeedup, or max41asall37coverage.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row)
    new=old+stream.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    for target,data in [(ledger,new),(manifest,newpins)]:
        temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
    record=dict(id='N891',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
        previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
