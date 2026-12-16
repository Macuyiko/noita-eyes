"""Reviewed N83/N84 entries, with explicit N83 budget limitation."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n') and b'N83,' not in old and b'N84,' not in old
n83=ROOT/'experiments/source_interior';n84=ROOT/'experiments/bank_tokens'
a=json.loads((n83/'results/audit.json').read_text());b=json.loads((n84/'results/audit.json').read_text())
assert a['status']=='PASS' and a['target_status']=='UNKNOWN' and a['aggregate_deterministic_ceiling_verified'] is False
assert b['status']=='PASS' and b['exhaustive_key_streams']==98304 and b['actual_key_fits']==0
manifest=ROOT/'SHA256SUMS.txt';prior=manifest.read_bytes();before=hashlib.sha256(old).hexdigest().encode()+b'  ledger.csv'
assert prior.count(before)==1
rows=[
 ['N83','Original source-policy body-only cap30 optional-initial-identity actual probe','INVALID_TEST',
  'INVALIDasverified1000aggregate-deterministic-unit budget; recordedUNKNOWNnative outcome notexclusion. Samepublicrecipe N78A06:body[1:]/cap30/centerselectionALLOWED;noforcedselector-equalitywindows. Separate3editN79derivative/10368tinycases2592firstidentities+32oracles16SAT16UNSATPASS. Actualall1036retained/body1027/train937/suffix90/W1full103body102train92. One4worker1200wall1000detPARAMETERrun returnsUNKNOWN/noincumbent at1200.530531wall,REPORTED2084.548297det>1000;NOceilingverification/retrodefinition.567080branches231193conflicts/1204.627109processSecs/exit0reaped/no1320kill. Inverseposition/modeldiff/view/sourceartifactauditPASS2109ae19 explicitlyBUDGETFALSE;no fullnativeproof/recovery.16preparedtwo-recipe controls UNRUN/noletterfit/initialmarkerclaim/meaning/solution. N82narrowflag/failuresunchanged;futurebudgetaccountingmustbefrozenvalidatedorwall-only.',
  'experiments/source_interior/RESULTS.md',
  'Verified aggregate-work semantics or explicitly wall-only future accounting plus calibrated coordinated bank/order inference; do not count parameter request as enforced total, UNKNOWN as exclusion, hypothetical omitted-first/startmarker/30alphabet as facts, or rewrite this failed/inconclusive trial as a key.'],
 ['N84','Exact static-token two-bank factorization and colored reuse-distance mechanics','OBSERVED',
  'MODEL-CONDITIONALONLY:giveninitialcenterH rawuniquelydeterminesreserve-tokenownership independentofinitialorder/banks; selectedtokenMTFwithinitsfixedbank/Noneidentityleavesbanks. Repeatdistance1+samebankdistinctinterveningtokens;firstdistanceq+previoussamebankinitiallybehind. 98304degree4key-streams491520cells122880identityevents/4096fixedHcohortsPASS;8GIVENN79keys8288fullcells+16raw-keyconjugations16576cellsPASS. Independentinverseownership/inversepositions/literalslice-setauditPASSea879fea+2realtracevalidatornegatives. Conditional82bankbitsnot413bitordersearchshortcut/identifiability/recovery;N49constantFpowerlawNOTapplicable. ExistingN79N83sources/failuresunchanged/full1036integrityonly. ZERO native/actualkey/letterfits/HTTP/foreigncode/meaning/exclusion/solution.',
  'experiments/bank_tokens/RESULTS.md',
  'Separately frozen calibrated bank-partition and initial-order recovery with actual work budgets/controls; not suppliedH/key replay as blind recovery, repeated-only support as full compatibility, low-diversitycut as historical key, or a smaller variable representation as meaningful plaintext.']]
s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n').writerows(rows)
new=old+s.getvalue().encode();ledger.write_bytes(new)
after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv';manifest.write_bytes(prior.replace(before,after))
assert ledger.read_bytes().startswith(old) and manifest.read_bytes().replace(after,before)==prior
print('PASS:N83budget limitation+N84mechanics appended; earlier ledger bytes and other pins preserved.')
