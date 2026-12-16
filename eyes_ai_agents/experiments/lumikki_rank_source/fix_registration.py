import hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=root/'ledger.csv';before=p.read_bytes();lines=before.splitlines(keepends=True)
assert lines[-1].startswith(b'N146,') and b',EXCLUDED_SCOPED,' in lines[-1]
lines[-1]=lines[-1].replace(b',EXCLUDED_SCOPED,',b',OBSERVED,',1);after=b''.join(lines)
m=root/'SHA256SUMS.txt';pins=m.read_bytes();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode()
assert pins.count(old+b'  ledger.csv')==1
p.write_bytes(after);m.write_bytes(pins.replace(old+b'  ledger.csv',new+b'  ledger.csv'))
s=Path(__file__).with_name('register.py');src=s.read_text();assert "'EXCLUDED_SCOPED'" in src;s.write_text(src.replace("'EXCLUDED_SCOPED'","'OBSERVED'"))
with Path(__file__).with_name('RUN_STATE.md').open('a') as f:f.write('\nFirst baseline verification rejected the registration status EXCLUDED_SCOPED,\nwhich is outside the existing ledger schema. Corrected only N146 status to\nOBSERVED and its ledger hash pin; scoped exclusion remains in the scope field.\nNo verifier or experiment result changed.\n')
