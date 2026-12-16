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
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
    old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N869,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
    assert pin and pin[1].decode()==sha(old)
    audit=json.loads((HERE/'audit.json').read_bytes())
    assert audit['status']=='PASS'and audit['recovery_gate_pass']
    output=io.StringIO(newline='');writer=csv.writer(output,lineterminator='\r\n')
    writer.writerow(['N870','Unknown static independent Naugam read positions: tiny scope distinction and29-card recovery','OBSERVED',
        'NEW arbitrary root/shared UNKNOWN read set R, delta1 D=1-S; all ordinary inputs inclraw0, one translation gauge firstinput0, no PTties/crib/language. Immutable N862 slot core uses allp heads plus global independent U/cardinality. Exact40392 anchored tiny roots vs complete projectedSAT agree; p9 UNIQUE root uses3-maximal nonextendable positions, ZERO maximum4-extensible roots; double negative0; unusedU/repeatedprefix covered;680mask/16gate assignments PASS. Fresh870100 p29D28S2 R11 maximal nonextendable14:93387vars433573clauses262states known full certificate BEFORE any fit. Painless16Kissat4Horde16CPU32GiB120soft180outer SAT23.016051native23.799606overall EXACTroot/all261heads/all87reserve; strict one-source gate PASS.16workers actually search1854342conflicts1439197065props, noOOM/guards/retries. Independent stationary allroots/source/known+returnedclauses/states/readonlymount/image/terminal/hash auditPASS. No83/actual fit; full1036 solecorpus loaded. Capability control notrepeatnull/blind historical forecast/uniqueness/PTkeylanguage solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_unknown_readset/RESULTS.md',
        'Separately freeze full83 planted nonextendable-mask recovery gate before actualfit; no29as83capability, native masks unusedUasdifferentkeys, universalnodoublesasestablished, or oldwindow negativesinherited by smaller nonextendable sets.'])
    new=old+output.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    temp=HERE/'ledger_append.tmp';temp.write_bytes(new);os.replace(temp,ledger)
    temp=HERE/'manifest_update.tmp';temp.write_bytes(newpins);os.replace(temp,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')


if __name__=='__main__':main()
