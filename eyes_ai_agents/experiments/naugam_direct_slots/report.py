import csv
import hashlib
import io
import json
import os
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()


def main():
    result=json.loads((HERE/'result.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes())
    assert audit['status']=='PASS'
    rows=[]
    for rec in audit['outcomes']:
        reserve='none'if rec['reserve']is None else str(rec['reserve'])
        rows.append(f"| {rec['tag']} | {rec['status']} | {rec['native_seconds']:.6f}s | {rec['gate_pass']} | {reserve} |")
    full_pass=len(audit['outcomes'])==2 and all(r['gate_pass']for r in audit['outcomes'])
    conclusion=('Both frozen strict recovery gates pass on these exposed sources.'if full_pass else
        'Full83 recovery remains unresolved; the full capability gate has not passed.')
    report='''# Direct destination update: unchanged cipher model, new CNF

N872 replaces sequential conditional-swap muxes with direct destination clauses.
For unrotated child slot q, parent A, emitted card c, one-hot input selectors H:

```text
H[q]                  implies B[q] = A[q+D]
H[q-D]                implies B[q] = c
neither H[q] nor H[q-D] implies B[q] = A[q]
then rotate B right by S
```

For nonzero D the two selector cases cannot coincide (global exactly-one).
Parent readout establishes A[h]=c, so the partner receives c exactly. Every
other slot remains unchanged. D0 directly inherits A. Each output bit uses
one variable/five guarded clauses, rather than two mux variables/eight clauses.
This equivalence is algebraic, not an observation about Noita plaintext.

All other mechanics and hypotheses remain N870/N871: common arbitrary root,
static unknown independent read set on delta1 cycle, all first inputs ordinary,
one translation gauge first input0; no PT ties/crib/hints/language/free decks.
Complete emitted-card channels, root permutation and global mask retained.
Universal prevention of doubles is assumed, not established for the Eyes.

All48 local exclusive-head truth rows and41280 anchored tiny roots agree with
complete projected SAT root sets and an independent stationary-position replay.
p5 all five S/D pairs include D0/S0, positive/double-negative; p7 positive;
exact previous p9 nonmaximum-read-set fixture gives the SAME unique root.
Native tiny SAT/UNSAT/SAT passes. No smaller CNF was accepted without recovery.

| Case | Variables old -> new | Clauses old -> new | States |
|---|---:|---:|---:|
| 29 |93387 ->55542|433573 ->320038|262|
| 83 |1129693 ->648044|5344727 ->3899780|830|

Source JSON files are BYTE-IDENTICAL to N870870100/N871870200. Same root,
input words, unknown source read positions, training/reserve splits and
parameters. Both known full clause/state certificates checked BEFORE any
native fitting. Native receives only read-only CNFs, never sources/truth.
29 train261/reserve87;83 train829/reserve207. First model frozen before
comparison; strict gate requires exact anchored root, all training heads,
all reserve symbols. Unused legal U bits need not match.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
'''+ '\n'.join(rows)+'\n\n'+conclusion+'''

Matched prior budgets/config: pinned Painless16Kissat4.0.2/Horde/default
diversification16CPU32GiB;29=120native180outer,83=600native660outer, sequential.
No native retry, seed sweep, warm starts, extra key/PT assumptions or guard/OOM.
The previous29 run took23.016051s; previous83 was UNKNOWN604.043541s.
Any timing difference is a diagnostic on these exposed cases, not a general
speed ranking or independent repetition. UNKNOWN excludes nothing and provides
no compatibility witness. Exact known certificates are distinct from recovery.

Independent audit validates immutable wrapper/oracles and untouched core
helpers/methods, every tiny root, all known/returned clauses and full physical
states, stationary replay, exact source byte identity/reencryption, strict
evaluation, worker counters, mounts/resource limits/image/native terminal
records and hashes. Audit PASS is not automatic full recovery.

No actual Eyes fit. Full1036 sole corpus loaded/hash checked, not truncated or
replaced by controls. All sources/data exposed; no blind historical forecasts,
distribution-matched null, p-value, actual PT/key/language/mechanism or solution.
Raw0-based/header-inclusive/half-open. Exact input/key/code/CNF/native hashes
in result/preflight/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_direct_slots/check.py
```
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N871,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
    assert pin and pin[1].decode()==sha(old)
    output=io.StringIO(newline='');writer=csv.writer(output,lineterminator='\r\n')
    outcome='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f} strictgate={r['gate_pass']} reserve={r['reserve']}"for r in audit['outcomes'])
    writer.writerow(['N872','Direct guarded destination CNF for unchanged unknown-read-set Naugam recovery','OBSERVED'if full_pass else'UNRESOLVED',
        'NEW equivalent directslotupdate Hq=>partner,Hq-D=>emittedc,neither=>inherit; onevar5clauses vs2muxvars8 perbit, D0inherit. Same N870/N871 arbitraryroot/globalunknown independentU/commonreset/ordinaryraw0/translationfirsthead0/noPTties/hints/crib/language.48guardtruthrows+41280anchoredtinyroots/completenativeprojectedsets allS5/D0/S0/p7/p9oldunique PASS. Byteidentical exposed87010029train261reserve87/87020083train829reserve207; allknownclauses/states BEFOREfit. Counts29 55542vars320038clauses262states vsold93387/433573;83 648044/3899780/830 vs1129693/5344727. SamePainless16Kissat4Horde16CPU32GiB120-600soft180-660guards, sequential83onlyafter29pass: '+outcome+
        '. NoOOM/outerstops/retries/seedtuning. Independentstationaryallroots/exactsource/helperidentity/knownreturnedfullclauses-states/evaluation/mount/image/worker-terminal-hash auditPASS distinctfromrecovery. No actualfit; full1036solecorpusloaded; no generalperformance/PTkeylanguage/compatibility/exclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_direct_slots/RESULTS.md',
        'If83unresolved: concrete additional propagation e.g. independently validated root label-position bijection channel, after ledger inventory; no unchanged longer direct-CNF retry, smallerformula/counterworkasrecovery, or29passas83. If fullgatepasses, separatelyfreeze actual/control fitting.'])
    new=old+output.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    temp=HERE/'ledger_append.tmp';temp.write_bytes(new);os.replace(temp,ledger)
    temp=HERE/'manifest_update.tmp';temp.write_bytes(newpins);os.replace(temp,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N872',outcome)


if __name__=='__main__':main()
