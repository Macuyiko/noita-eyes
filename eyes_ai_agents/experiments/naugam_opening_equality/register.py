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
    audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N873,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    writer.writerow(['N874','Common second output forces equal second heads under universal-no-double common-root Naugam','OBSERVED',
        'MODEL-CONDITIONAL corollary N500/N845 sibling-passive-touch, arbitraryR/D/S: two different initialoutputs then sharedsecondc imply neitherfirstswap touchesc; else untouchedotherbranch puts c at h+D+S outsideR. Thus secondheads equal. Ordinaryfirstheads inR/commonroot/UNIVERSALnodoubles essential, not N869nonce or differentresets. Full1036 actualraw0 all9distinct/raw1 all66 => raw1head equalityONLY underexactmodel, no namedPT/actualhead/key/language/wholeisopolicy. Literal allindependentR cycles3/5/7/9/11/allSdelta1/allfirstpairs/commonsecondcards/2labelroots 56248cases; independent positiontransport matches. Generality mathematicalproof+labelrename, notn! or2^83 enumeration. Negative5D4S2R012 words02/11 ->CT04/14 hasNO observed doubles butdifferent secondheads, invalidatesunconditionalinference. Producer.036s/noSAT/noactualfit; raw0basedinclusive/fullsolecorpushashes. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/naugam_opening_equality/RESULTS.md',
        'Use as logically derived opening input relation only inside this exact calibrated model; no blanket plaintext fact/full equality policy, nonce inference, independent newclue/pvalue, or actualfit before fullrecoverycalibration.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),
        original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N874')


if __name__=='__main__':main()
