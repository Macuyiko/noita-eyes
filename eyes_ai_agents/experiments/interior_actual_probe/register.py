"""Reviewed N82 ledger append without changing earlier evidence."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';old=ledger.read_bytes();assert b'N82,' not in old and old.endswith(b'\n')
audit=json.loads((Path(__file__).parent/'results/audit.json').read_text())
assert audit['status']=='PASS' and audit['result_scope']=='UNVERIFIED_NATIVE_INFEASIBLE' and audit['exclusion_claim'] is False
manifest=ROOT/'SHA256SUMS.txt';original=manifest.read_bytes();before=(hashlib.sha256(old).hexdigest()+'  ledger.csv').encode()
assert original.count(before)==1
row=['N82','Exploratory actual-corpus cap26 interior-insertion plus assumed selector-word windows','OBSERVED',
     'UNVERIFIED_NATIVE_INFEASIBLE/no candidate,NOTexclusion:oneactual946train90suffix fit/99UNPROVENselectorwordequalities/shared83reset/allinsertdepths mirror/cap26/excludeinsertionslot/ordinaryfirsts. CP-SAT4worker1200wall1000detlimits returns30.175747native/21.821573det/34.434039processSecs/124900branches464conflicts;exit0reaped/no1320parentkill. RecoverycapabilityNOTvalidated/N79N80N81failuresunchanged. 16controlsPREPAREDunique non-global/161-197cellchanges/543header-context-windowpins/bothcuts+hist+patterns preserved;independentpreparationPASS. ZeroCONTROLfits/rank/letterfits/meaning/key/solution. Source-input-mask-process auditPASS8370358c NOTindependentencoding/nativebranch/UNSATproof. Installedproofswitchinventory+officialdoc pureSATrestrictions doNOTcertifythisinteger-model flag. Publicbody-only30slot/activecenterallowedrecipeNOTtestedhere;N83separate,controlopportunitymustaccountbothmodels.',
     'experiments/interior_actual_probe/RESULTS.md',
     'Independently checkable exact-scope contradiction or distinct source-grounded candidate pipeline; not nativeINFEASIBLE as proven exclusion, failed calibration as green, conditional window identities/header/alphabet as facts, unrun controls as significance, or changing this recipe to rewrite N82success.']
s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n').writerow(row)
new=old+s.getvalue().encode();ledger.write_bytes(new)
after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv';manifest.write_bytes(original.replace(before,after))
assert ledger.read_bytes().startswith(old) and manifest.read_bytes().replace(after,before)==original
print('PASS: N82 appended; prior ledger and all other pins preserved.')
