"""Repair only the newly appended status token to the baseline CSV vocabulary."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt'
old=ledger.read_bytes();manifest=pins.read_bytes();prefix=(HERE/'ledger_before.bin').read_bytes()
assert old.startswith(prefix)
row=old[len(prefix):];assert row.startswith(b'N901,') and row.count(b'MODEL_CONDITIONAL')==1
new=prefix+row.replace(b',MODEL_CONDITIONAL,',b',OBSERVED,',1)
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest)
assert m.group(1).decode()==hashlib.sha256(old).hexdigest()
(HERE/'registration_initial.json').write_bytes((HERE/'registration.json').read_bytes())
(HERE/'ledger_initial_registered.bin').write_bytes(old)
ledger.write_bytes(new);pins.write_bytes(manifest[:m.start(1)]+hashlib.sha256(new).hexdigest().encode()+manifest[m.end(1):])
record=json.loads((HERE/'registration.json').read_bytes())
record.update(new_sha256=hashlib.sha256(new).hexdigest(),status_vocabulary_correction='MODEL_CONDITIONAL is not permitted; OBSERVED with model-conditional scope retained verbatim',historical_prefix_unchanged=new.startswith(prefix))
(HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
