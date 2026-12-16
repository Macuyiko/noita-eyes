"""Write the terminal report/append-only ledger record after independent audit."""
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
    rec=result['outcome'];passed=rec['recovery_gate_pass'];status=rec['status']
    reserve='no predictions returned'if rec['reserve_matches']is None else f"{rec['reserve_matches']}/207 reserve symbols"
    conclusion=('The strict frozen recovery gate PASSES on this one planted source.'if passed else
        'The strict frozen recovery gate has NOT passed. This model remains uncalibrated at83 cards; no actual Eyes fit follows.')
    report=f'''# Full83 unknown-read-set recovery gate: {status}

N871 follows the successful N87029-card gate. Unchanged byte-identical
fixed-slot encoder/core/oracle: common arbitrary root reset, emit card at h,
swap h/h+D, rotate right S. Unknown STATIC independent read set U on delta1
cycle, up to41 positions. Only coordinate gauge first panel first input0.
All nine first inputs ordinary, no PT ties/hints/crib/language/nonce/free decks.
Universal no-double mechanism is assumed, not established for Noita.

Fresh source870200: p83/D17/rightS67, unknown source R37 (maximal independent,
nonextendable to41). The offsets are the affine POSITION transport of D33/S8
by inverse41=81, not a transformation of ciphertext labels or a numerical key
assumption. Nine full panel lengths match the sole corpus. Train829 cells,
last23 per row reserved (207), all83 labels/all37 source input heads in train.
No seed resampling. Known full5344727-clause/830-state extension checked BEFORE
native fitting; native only sees read-only CNF, never source/head/mask/truth.
1129693variables. Known-key existence is NOT native unknown-key recovery.

| Native result | Resolution | Overall | Evaluation |
|---|---:|---:|---|
| {status} | {audit['native_seconds']:.6f}s | {audit['overall_seconds']:.6f}s | {reserve} |

{conclusion}
Do not turn UNKNOWN into a compatibility result or cipher exclusion. A returned
different valid root, if any, is only compatibility and fails the strict gate.
No uniqueness conclusion or general performance claim follows from a plant.

Pinned N825 Painless/Kissat4.0.2/Horde,16workers/16CPU32GiB,
600native soft/660outer guard; no retry/seed/options sweep. No OOM/outer stop.
All16 actually searched: {audit['conflicts']} conflicts,
{audit['propagations']} propagations. Independent audit PASS validates code
byte identity/preceding29 gate/source regeneration/cycle/maximality/offset
transport/full known clauses/literal plus stationary replay/mount/limits/
image/hash/worker counters/native terminal state. Audit PASS is distinct
from the full recovery criterion, whose value is {passed}.

No actual fit: all1036 sole-corpus cells loaded/hash checked, no fixture
substitution/truncation. Exposed synthetic capability control, not a repeat-
matched null, blind historical forecast, recovered Noita PT/key/language,
or solution. Raw0-based/header-inclusive/half-open. Exact key/input/code/
CNF/image/log hashes in result/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

Separate descriptive combinatorics (not fitted to ciphertext): among83-cycle
fixed read sets there are1987879465 of size37,83 of maximum size41, and
221806434537978679 independent sets including empty, across all sizes.
Counts verified by independent path DP vs closed formula and8184 tiny masks.
They count potential alphabet shapes BEFORE data, not compatible roots;
arbitrary unused-U completions must never be counted as independent keys.
The unknown-set generalization adds flexibility; it is not a free restatement
of the contiguous-input community model. It leaves its old results unchanged.

```text
uv.exe run --no-project python -B experiments/naugam_unknown_readset83/check.py
```
'''
    (HERE/'RESULTS.md').write_text(report)
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N870,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
    assert pin and pin[1].decode()==sha(old)
    output=io.StringIO(newline='');writer=csv.writer(output,lineterminator='\r\n')
    writer.writerow(['N871','Full83 Naugam unknown independent read-set planted recovery gate',
        'OBSERVED'if passed else'UNRESOLVED',
        'NEW full83gate afterN87029pass. Immutable encoder/core/oracle all83 head selectors/globalunknown independentU delta1/commonroot/ordinaryraw0/translation firsthead0/noPTties/hints/crib/language. FixedD17S67 position-scaled community33/8. Fresh870200R37 maximalnonextendable41/all83labels-all37heads intrain829/reserve207;1129693vars5344727clauses830states known certificate BEFOREnative. Painless16Kissat4Horde16CPU32GiB600soft660outer '+status+
        f" native{audit['native_seconds']:.6f}/overall{audit['overall_seconds']:.6f}; strictgate={passed}, {reserve}. All16searched{audit['conflicts']}conflicts/{audit['propagations']}props/noOOM/outerguard/retry. Independentprecedinggate/code/source/cycle/offset/fullknownclause-physical-stationary/native-hash-isolation-terminal auditPASS NOTautomaticrecovery. No actualfit;1036solecorpusloaded. Descriptive readsetcounts viaDP+formula8184tinymasks:37shapes1987879465 vs41shapes83, NOTfeasiblekeys/independentunusedU witnesses. NoPTkeylanguage/Noita compatibility/exclusion/solution. AuditSHA256="+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_unknown_readset83/RESULTS.md',
        'Concrete stronger inference/encoding or separately calibrated low-description read-set structure, if strictgate fails; no unchangedlongerretry, UNKNOWNasnegative/compatibility,29as83capability, or uncharged arbitrary-mask flexibility. If passes, separatelyfreeze target/control protocol before actualfit.'])
    new=old+output.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    temp=HERE/'ledger_append.tmp';temp.write_bytes(new);os.replace(temp,ledger)
    temp=HERE/'manifest_update.tmp';temp.write_bytes(newpins);os.replace(temp,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N871',status,'RECOVERY',passed)


if __name__=='__main__':main()
