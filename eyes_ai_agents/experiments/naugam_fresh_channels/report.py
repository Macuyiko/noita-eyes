import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()


def main():
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    table=[]
    for r in audit['outcomes']:
        reserve='none'if r['reserve']is None else str(r['reserve'])
        table.append(f"| {r['tag']} | {r['status']} | {r['native_seconds']:.6f}s | {r['gate_pass']} | {reserve} |")
    passed=len(audit['outcomes'])==2 and all(r['gate_pass']for r in audit['outcomes'])
    conclusion='Both strict gates pass on these exposed controls.'if passed else 'The full83 strict recovery gate has not passed; actual Eyes fitting remains uncalibrated.'
    report='''# Proved fresh-output head channels on unchanged physical CNF

N877 appends only N876's logically implied head inequalities to N873. For
each row pair, stop at the FIRST reused label in either combined history.
Before that frontier, different CT labels imply different heads, so append
!H[left,t,h] or !H[right,t,h] for every possible h. Common fresh outputs do
NOT imply equal heads. No continuation/restart after reuse or PT-word ties.

N876's proof is independent of universal no-doubles. This experiment retains
the exact N873 unknown-independent-read-set Naugam model: common arbitrary
root, ordinary first inputs, direct full-slot states+root matrix, delta1,
no hints/crib/language/nonce/free decks. It does not test the entire broader
partner-function/shared-shuffle class of the theorem or drop any model premise.

| Case | Variables unchanged | Clauses old -> new | Proven inequalities |
|---|---:|---:|---:|
|29|58007|330130 ->330507|13 (377 binary clauses)|
|83|668545|3997222 ->4013324|194 (16102 binary clauses)|

Every original variable, operation, clause, state and root-matrix bit is
unchanged. No new variables. Independent audit compares actual CNF byte
prefixes against N873 and EVERY appended clause against a separate freshness
scan and selected-head IDs. Same41280 anchored tiny roots give exactly the
previous complete feasible-key sets (all S5/D0/S0/p7/p9, double-negative).
Known/returned clauses and literal/stationary physical states check, native
tiny SAT/UNSAT/SAT passes. Unknown read-mask completions are not extra keys.

BYTE-IDENTICAL exposed controls870100/870200, same root, words, masks,
parameters, training/reserve:29 train261/reserve87;83 train829/reserve207.
All known full certificates checked BEFORE native fitting. Worker sees only
read-only CNFs, never keys/words/masks/truth. Cuts use ONLY control ciphertext
and the proved rule, not known source heads. First returned model frozen
before exact anchored-root/all training-head/all reserve-symbol comparison.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
'''+ '\n'.join(table)+'\n\n'+conclusion+'''

Pinned Painless16Kissat4.0.2/Horde/default diversification16CPU32GiB,
29=120native180outer;83=600native660outer, sequential83 only after29 pass.
No OOM/external guard, retry, seed/options sweep or model relaxation.
N873 previous29 exact12.198176s;83 UNKNOWN604.010512s. These are paired
diagnostics on exposed sources, not a general speed ranking/independent
replication. UNKNOWN gives neither compatibility nor an exclusion. Known
extensions and a successful audit are not unknown-key recovery by themselves.

No actual Eyes fit. N876 derives131 actual inequalities, but only controls
are fitted here. Controls have their own fresh-prefix structure/counts; they
are capability tests, not distribution-matched nulls or proof that actual
recovery would have the same difficulty. Full1036 sole actual corpus loaded/
hash checked, not truncated or replaced by fixtures. Raw0-based/header-
inclusive/half-open. No actual key/PT/language/mechanism/solution or p-value.
Exact source/key/code/CNF/log/image hashes in result/preflight/audit JSON.
Corpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_fresh_channels/check.py
```
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N876,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    outcomes='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f} strictgate={r['gate_pass']} reserve={r['reserve']}"for r in audit['outcomes'])
    writer.writerow(['N877','Proved fresh-output head inequality channels on unchanged root-bijection CNF','OBSERVED'if passed else'UNRESOLVED',
        'NEW N876 redundant !Hleft,t,h or!Hright,t,h beforeFIRSTpairwiseCTreuse only; noPTties/hints/nonce/modelchange. Exact N873 arbitraryroot/staticunknown independentR/delta1/directslot+rootmatrix, alloldvarsopsclausesstates unchangedPREFIX/no newvars. Same41280tinyroots/completesetsallS5/D0/S0/p7/p9+nativeSATUNSATSAT PASS. Byteidenticalexposed87010029train261reserve87/87020083train829reserve207; knownfullclause/statecerts BEFOREfit.29 58007vars330507clauses(+377/13rules);83 668545/4013324(+16102/194rules). Rules fromCT notsourceheads. Same16Kissat4Horde16CPU32GiB120-600soft180-660outer sequential83after29strictpass: '+outcomes+
        '. NoOOM/guard/retry/settings-seedsweep. IndependentactualoldCNFprefixbytes/ALLnewclauses-vs-separatescan/inputIDs/knownreturnedclausesphysical-stationary/source/evaluation/caps/image/workerterminal/hash auditPASS separatefromrecovery. Actualunfit/all1036loaded; its131ineq onlyN876logicalextraction. Differentcontrolfreshstructure notmatchednull; no generalranking/PTkeylanguage/compatibility/exclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_fresh_channels/RESULTS.md',
        'If full83 gate fails, seek stronger justified trace/position inference or different recovery method; no unchangedlongerfresh-CNF/seedretry, restartingcuts afterreuse, cutsasPTidentity, or29successas83. If passes, separatelyfreeze actual/control protocol.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N877',outcomes)


if __name__=='__main__':main()
