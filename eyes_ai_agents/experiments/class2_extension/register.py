"""Reviewed N77 ledger addition; preserves every earlier byte and manifest pin."""
import csv
import hashlib
import io
from pathlib import Path

root=Path(__file__).resolve().parents[2]
ledger=root/'ledger.csv'
old=ledger.read_bytes()
assert hashlib.sha256(old).hexdigest()=='31eb4a41544dc39ad32f04cd94f406f87f5d21cccc1ebc0b5899735c7dce191d'
assert old.endswith(b'\n') and b'N77,' not in old
assert (root/'experiments/class2_extension/results/audit.json').is_file()
assert (root/'experiments/class2_extension/results/corollary.json').is_file()
row=['N77','Exact noncommuting class2 exponent5 hidden-action extension and nilpotent corollary','OBSERVED',
     'EXCLUDED ONLY same3registered constant maps: prefix47labels allcollapse/1081pairs; full68/2278. Freegroup15625, arbitrary unseenstates/nonnormalstabilizers/orbits. 32GIVENactionpositives+17negatives/640arithmetic gatesPASS; independent symmetric-coordinate DFS/leftclosure ALL115analyses+4artifactnegativesPASS9b36f25b. 16fullcorpusglobalrenamings invariant, NOTstatistical controls. 8.268778s/157325gzipbytes; ZEROUNKNOWN/key-languagefits/HTTP. POSTRUN proof: full looplattice Z3 forbids ANY finite-class nilpotent generated action; prefixindex4 forbids finite odd-order nilpotent actions. Separate directsource minor-gcd confirms. N77prefix alreadyENTAILEDbyN76lattice+lemma, NOTindependent signal; frozenfiles unchanged. No map/plaintext/selector premise established, no generalcipher exclusion/historicalkey/meaning/solution.',
     'experiments/class2_extension/RESULTS.md',
     'Genuinely identifying complete-mechanism/meaning evidence or distinct calibrated recovery; not exponent/class variants as independent evidence, raw isomorphs as equal plaintext, nilpotent-map exclusion as historical cipher identification, or compatibility fixtures as blind key recovery.']
stream=io.StringIO(newline='')
csv.writer(stream,lineterminator='\r\n').writerow(row)
updated=old+stream.getvalue().encode()
ledger.write_bytes(updated)
manifest=root/'SHA256SUMS.txt'
data=manifest.read_bytes()
before=b'31eb4a41544dc39ad32f04cd94f406f87f5d21cccc1ebc0b5899735c7dce191d  ledger.csv'
assert data.count(before)==1
after=hashlib.sha256(updated).hexdigest().encode()+b'  ledger.csv'
manifest.write_bytes(data.replace(before,after))
assert ledger.read_bytes().startswith(old)
assert manifest.read_bytes().replace(after,before)==data
print('PASS: N77 appended; all prior ledger bytes and other manifest pins preserved.')
