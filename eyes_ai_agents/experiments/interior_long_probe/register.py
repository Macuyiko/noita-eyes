"""Reviewed N80 ledger addition with byte-preserving manifest update."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';old=ledger.read_bytes()
assert b'N80,' not in old and old.endswith(b'\n')
audit=json.loads((Path(__file__).parent/'results/audit.json').read_text())
assert audit['status']=='PASS' and audit['runtime_probe_gate'] is False and audit['probe_status']=='UNKNOWN'
manifest=ROOT/'SHA256SUMS.txt';original=manifest.read_bytes()
oldhash=hashlib.sha256(old).hexdigest()
before=(oldhash+'  ledger.csv').encode();assert original.count(before)==1
row=['N80','Userauthorized tenminute same-model interior-insertion calibration runtime probe','OBSERVED',
     'FIRSTprespecifiedN79plant0 remainsUNKNOWN/noincumbent at600wall/300detlimits, same688prefix/model/seed/runtimecontents/proto49575493verified. Actual600.080684native/195.026630det/603.899861processSecs;589401branches135755conflicts965230699propagations128defaultinternalrestarts. Normalexit0/reaped/no720parentkill. Original60s/all8gate+3coveragefailures unchanged. FirstprobeFAILEDso4laterlongprobesNOTlaunched/noescalationwithinN80. Independentinput/proto/source/process/runtimeauditPASS070220ac;no nativebranch/globalproof. Windowslauncher+actualchild CPUobserved;kill-treefallbackNOTvalidatedbecauseunused;deniedreadonlyprocess/auditqueries retriedescalated unchanged. ZEROactualNoita/control/letterfits/key/meaning/exclusion/solution.',
     'experiments/interior_long_probe/RESULTS.md',
     'Substantive identifying information or coordinated calibrated inference; not another timeout/seed/plant within this stopped runtime probe, UNKNOWN as exclusion, logging as mechanism evidence, or unchanged failed N79admission as successful key recovery.']
s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n').writerow(row)
new=old+s.getvalue().encode();ledger.write_bytes(new)
after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv'
manifest.write_bytes(original.replace(before,after))
assert ledger.read_bytes().startswith(old) and manifest.read_bytes().replace(after,before)==original
print('PASS: N80 appended; prior ledger and other manifest pins preserved.')
