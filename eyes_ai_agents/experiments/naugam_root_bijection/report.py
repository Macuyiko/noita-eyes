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
    table=[]
    for rec in audit['outcomes']:
        reserve='none'if rec['reserve']is None else str(rec['reserve'])
        table.append(f"| {rec['tag']} | {rec['status']} | {rec['native_seconds']:.6f}s | {rec['gate_pass']} | {reserve} |")
    full_pass=len(audit['outcomes'])==2 and all(r['gate_pass']for r in audit['outcomes'])
    conclusion=('Both strict recovery gates pass on these two exposed controls.'if full_pass else
        'The full83 strict recovery gate has not passed. Actual Eyes fitting is not admitted by this calibration.')
    text='''# Root card-position bijection on unchanged direct states

N873 adds only a redundant root matrix P[card,slot] to N872:

```text
P[c,q] <=> initial_deck[q] == c
exactly one true entry in each card row and each position column
P[first_card,q] <=> H[root_edge,q]
```

Every old variable, operation, clause and physical state remains an exact
unchanged prefix. The existing root range/permutation checks remain too.
Every prior valid root uniquely determines the matrix; no input/card/slot
value is hinted or fixed beyond the existing first-input0 translation gauge.
This is propagation information, not a new key assumption or cipher recipe.

One-hot root position encodings already occur in N672/N673's different
projected card-position system. This tests the specific root channel on the
direct full-slot-state N872 encoding with UNKNOWN independent read positions,
common root reset, all first cells ordinary, no PT ties/cribs/language/nonce.
Universal no-doubles is assumed, not proved for Noita. No technique-novelty
or general speedup claim is made.

All41280 anchored tiny roots give EXACTLY the previous complete projected SAT
key sets. p5 all five S/D pairs include D0/S0 and double-negative cases, p7,
and the previous p9 unique nonmaximum-set source. Every known/returned clause
and full state/matrix readout checks. Native tiny SAT/UNSAT/SAT passes.
Independent auditor compares each actual new CNF's entire base prefix against
the immutable N872 CNF bytes, plus operations/heads/states and helper hashes.

| Case | Variables base -> new | Clauses base -> new | States |
|---|---:|---:|---:|
|29|55542 ->58007|320038 ->330130|262|
|83|648044 ->668545|3899780 ->3997222|830|

BYTE-IDENTICAL source87010029-card train261/reserve87 and source87020083-card
train829/reserve207, with the same keys, words, parameters and unknown masks.
Full known clause/state/matrix certificates checked BEFORE native fitting;
worker sees only read-only CNFs. First returned model frozen before comparison.
Strict gate requires exact anchored root, all training heads and all reserve
symbols; unused legal U bits may differ. Different compatible roots fail it.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
'''+ '\n'.join(table)+'\n\n'+conclusion+'''

Same Painless16Kissat4.0.2/default diversification/Horde16CPU32GiB,
29=120native180outer;83=600native660outer, sequential83 only after29 passes.
No seed/settings/longer-run retry, OOM or external guard stop. UNKNOWN is
unresolved recovery, neither a cipher exclusion nor a compatibility witness.
Previously exposed comparisons: N87229=16.698594s exact,83=UNKNOWN602.980765s.
These single exposed timings are diagnostics, not independent replications
or a general solver/encoding ranking. Known certificates are not recovery.

The initial preparation attempt had one copied source83 path error after the
source29 known check, BEFORE ANY native SAT call. It was corrected to the exact
immutable original path and recorded in setup_correction.json. No model,
source, native budget or search outcome was changed by that setup correction.

Independent audit PASS covers complete tiny key sets, full old-CNF byte/operation/
state prefixes, matrix bijection/bit links/readout, known and returned clauses/
states, stationary replay, exact source bytes/reencryption, strict evaluation,
worker statistics, image/readonly mount/limits/hashes/native terminal records.
Audit PASS must be distinguished from each native strict recovery result.

No actual fit. Full1036 sole corpus loaded/hash checked, not truncated or
replaced by controls. All sources/data exposed; no blind historical prediction,
distribution-matched null, p-value, actual Noita PT/key/language/mechanism or
solution. Raw0-based/header-inclusive/half-open. Exact hashes in result/
preflight/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_root_bijection/check.py
```
'''
    (HERE/'RESULTS.md').write_text(text)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N872,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
    assert pin and pin[1].decode()==sha(old)
    output=io.StringIO(newline='');writer=csv.writer(output,lineterminator='\r\n')
    outcome='; '.join(f"{r['tag']} {r['status']} native{r['native_seconds']:.6f} strictgate={r['gate_pass']} reserve={r['reserve']}"for r in audit['outcomes'])
    writer.writerow(['N873','Root card-position bijection and initial-readout channels on unchanged direct-slot CNF',
        'OBSERVED'if full_pass else'UNRESOLVED',
        'NEW redundant Pcard,slot iffrootID==card, row+col exactlyone, rootedgeH iffP. Every N872variable/clause/op/state unchangedPREFIX, nohint/PTties/crib/language/modelchange. Onehotnotnovel(N672differentpositionprojection); testnewcombination.41280anchoredtinyroots samecompletekeysets/allS5/D0/S0/p7/p9oldunique/nativeSATUNSATSAT PASS. Byteidentical87010029train261reserve87/87020083train829reserve207. Known full clause-state-matrix BEFOREnative. Counts29 58007vars330130clauses262states vs55542/320038;83 668545/3997222/830 vs648044/3899780. Same16Kissat4Horde16CPU32GiB120-600soft180-660outer sequential83after29strictpass: '+outcome+
        '. NoOOM/externalguard/settings-seed-longerretry. Initialsetupsourcepath correction BEFOREANY SATcall recorded no model/source/budget change. IndependentactualCNFprefixbytes/ops/states/completealltinyroots/matrix/knownreturnedclauses-states/source/caps/image/worker-terminal-hash auditPASS separatefromrecovery. Noactualfit/full1036loaded; no generalranking/PTkeylanguage/compatibility/exclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_root_bijection/RESULTS.md',
        'If full83 unresolved, change identifying inference or investigate necessary constraints analytically; no unchangedlongerroot-matrix/seedretry or accumulating redundant channels without a specific deduction. If passes, separatelyfreeze actual/control protocol before fitting.'])
    new=old+output.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    temp=HERE/'ledger_append.tmp';temp.write_bytes(new);os.replace(temp,ledger)
    temp=HERE/'manifest_update.tmp';temp.write_bytes(newpins);os.replace(temp,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N873',outcome)


if __name__=='__main__':main()
