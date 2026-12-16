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
    conclusion='Both strict recovery gates pass on these exposed controls.'if passed else 'Full83 strict recovery remains unresolved; no actual Eyes fit is admitted by this calibration.'
    report='''# Cross-time origin channels on unchanged physical CNF

N879 appends only newly proved N878 head inequalities to N877. For two
individually nonrepeating prior CT prefixes and distinct targets absent from
BOTH prefixes, forbid simultaneous heads h and h+(u-t)*S at times t,u.
This is hA-t*S != hB-u*S. No shared-label order condition or equal-PT premise.
Coordinates already represented by N877 aligned-fresh cuts are skipped;
all old clauses remain. No other cut selection uses source heads/key/mask.

Model remains N877 ordinary-first/common arbitraryroot/unknown independentR/
delta1/direct full-slot states/rootmatrix/aligned-fresh channels. No new key,
alphabet, language, nonce or input-word assumptions. Universalno-doubles
remains a model axiom here even though N878's extra inference does not need it.

| Case | Variables unchanged | Clauses old -> new | New origin coordinates |
|---|---:|---:|---:|
|29|58007|330507 ->335727|180 (5220 binary clauses)|
|83|668545|4013324 ->4280833|3223 (267509 binary clauses)|

All old variables, operations, states, rootmatrix and CNF bytes are an exact
unchanged prefix. No new variables. Same41280 anchored tiny roots produce
exactly the previous complete feasible-key sets, including all S5/D0/S0/p7/
p9 and double negatives. Unequal-clock clauses are exercised. Known/returned
clauses and physical states pass; native tiny SAT/UNSAT/SAT passes.

BYTE-IDENTICAL exposed870100/870200 sources, same root/words/read masks/
parameters:29train261/reserve87;83train829/reserve207. Full known extensions
checked BEFORE native fitting; native receives only read-only CNFs, never
keys/headwords/masks/valuations. First model frozen before strict comparison:
exact anchored root, all training heads, all reserve symbols. Unused legal U
completions do not need to equal source. Different valid keys fail the gate.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
'''+ '\n'.join(table)+'\n\n'+conclusion+'''

Same Painless16Kissat4.0.2/default diversification/Horde16CPU32GiB,
29=120native180outer,83=600native660outer sequential only after29 strictpass.
No OOM/external guard, retry, seed/settings sweep or budget extension. Previous
N87729=5.328564s exact,83=UNKNOWN603.686021s. A larger necessary constraint set
does not by itself demonstrate faster recovery. These are exposed paired
diagnostics, not independent replications or a general performance ranking.
UNKNOWN is neither compatibility nor exclusion. Known truth certificates
and independent audit PASS are distinct from unknown-key recovery.

Independent audit checks actual old CNF byte prefix/vars/ops/states and EVERY
new clause against a separate full cross-time scan: unique prefixes, union
fresh targets, excluded old coordinates, exact selected-head IDs and offset
SIGN hB=hA+(u-t)*S. Also complete tiny root sets, full known/returned clauses/
literal plus stationary replay, immutable source bytes, strict evaluation,
image/mount/caps/worker activity/native terminal records and exact hashes.

No actual Eyes fit. N878's2416 actual relations remain symbolic/logical.
Only the controls are fitted here; their prefix structure/counts differ from
the target, so they are capability examples, not matched statistical nulls
or proof of equal actual difficulty. All1036 sole actual corpus cells loaded/
hash checked. No truncation/fixture substitution, blind historic prediction,
p-value, actual PT/key/language/mechanism/solution. Raw0-based/header-inclusive/
half-open. Exact code/key/input/CNF/native hashes in result/preflight/audit.
Corpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
NEXT_DIRECTION.md is an UNEXECUTED root-carrier inference lead, not an outcome
or post-evaluation modification of this experiment.

```text
uv.exe run --no-project python -B experiments/naugam_origin_channels/check.py
```
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N878,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    outcomes='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f} strictgate={r['gate_pass']} reserve={r['reserve']}"for r in audit['outcomes'])
    writer.writerow(['N879','Proved cross-time stationary-origin head channels on unchanged N877 CNF','OBSERVED'if passed else'UNRESOLVED',
        'NEW N878 redundant hA[t]-tS !=hB[u]-uS forindividualuniquepriorprefixes/union-unseendifferenttargets; oldN876coordinates skipped. No sharedorder/wordties/hints/modelchange. ExactN877 commonroot/ordinaryfirst/unknownindependentR/delta1/directslots/rootmatrix/freshcuts; ALLoldvarsopsstatesclauses unchangedPREFIX/no newvars. Same41280tinyroots/completesetsallS5/D0/S0/p7/p9/unequalclocks/nativeSATUNSATSAT PASS. Byteidentical87010029train261reserve87/87020083train829reserve207, allknownfullcertsBEFOREfit.29 58007vars335727clauses(+5220/180rules);83 668545/4280833(+267509/3223). Same16Kissat4Horde16CPU32GiB120-600soft180-660outer sequential83after29strictpass: '+outcomes+
        '. NoOOM/externalguard/retry/seed-settingssweep. IndependentactualoldCNFprefixbytes/ALLnewcrossclockclauses/shiftSIGN/correctcoords/knownreturnedclausesphysical-stationary/source/evaluation/caps/image/workerterminal-hash auditPASS notautomaticrecovery. Actualunfit/full1036loaded; actual2416relations onlyN878symbolic. Notmatchednull/generalranking/PTkeylanguage/compatibility/exclusion/solution. NEXT_DIRECTIONrootcarrierUNEXECUTED. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_origin_channels/RESULTS.md',
        'If83unresolved, inventory/prove/calibrate direct root-origin-carrier channel or genuinely different recovery inference; no unchangedlongerpairwise-CNF retry, locallyfresh-only targets, arbitraryf/P clockremoval, or29passas83capability. If passes, separatelyfreeze actual/control fitting.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N879',outcomes)


if __name__=='__main__':main()
