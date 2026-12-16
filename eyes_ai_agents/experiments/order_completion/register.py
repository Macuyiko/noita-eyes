"""Reviewed append-only ledger registration, preserve all other manifest pins."""
import csv
import hashlib
import io
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
rows=list(csv.DictReader(io.StringIO(before.decode('utf-8'))));assert rows[-1]['id']=='N85'
entries=[['N86','Supplied-center and supplied-bank unknown-order completion diagnostic','OBSERVED',
 'Frozen-local-ID N85 (ledgerN85alreadyoccupied). Four exposed synthetic cases each H-only/H+truebanks;8fits600wall1worker.7UNKNOWN/1compatibleN81plant1HB;bothALL4original-keygatesFAILED. Returnedkeyswaps77/78depth34;937/946trainops90/90suffixcorrect/all1036support;two-keycoalescencecertificate NOToriginalkey/meaning.64tinyoracles+8fullyfixedtruthreplays+ownedtreewatchdog+inversepositionartifactauditPASS;fixedtruthnotrecovery. No actual/control/letterfits/exclusion. Evidenceindex2a27a163 auditchecker1c53d1f1. Rerunexclusiveauditwriteexistingfilefailurepreserved;originalauditunchanged.',
 'experiments/bank_completion/RESULTS.md','Calibrated inference without supplied center/banks and meaningful independent prediction; not compatibility/perfect suffix as original-key identification, UNKNOWN as exclusion, or unchanged failed exact-key gates as success.'],
 ['N87','Direct set-count initial-order completion with supplied center and bank partition','OBSERVED',
 'Frozen-local-ID N86. ALL4primitivegateFAILED:exposedN80plant0UNKNOWNat2000000candidateevals;N81plants1/2/3SATat713019/535462/2622evals0.925/0.661/0.163processSecs. GivenH/truebanksonly,noorder/S/suffix;firstwitnessonlyS=trainingused. Plant2originalordermodreflection;1/3nonoriginal937/946trainops;all3suffix90/90.64tinyexhaustiveoracles+5budgetboundaries+inversephysicalindependentauditPASS1cc118a8+3damagedrealwitnessrejections.4processesnormalexit/reaped/no180kill/nativecalls0. No fullsearchproof/blindrecovery/actual/control/letterfits/exclusion/solution.',
 'experiments/order_completion/RESULTS.md','Separately calibrated unknown-bank/center inference plus order completion and meaningful prediction; not supplied banks as recovered, three-of-four as ALL4 success, or matched suffixes as original key.']]
buf=io.StringIO(newline='');writer=csv.writer(buf,lineterminator='\r\n');writer.writerows(entries)
addition=buf.getvalue().encode();assert before.endswith(b'\n');after=before+addition
assert len(list(csv.DictReader(io.StringIO(after.decode()))))==len(rows)+2
oldhash=hashlib.sha256(before).hexdigest().encode();newhash=hashlib.sha256(after).hexdigest().encode()
lines=pins.splitlines(keepends=True);count=0;updated=[]
for line in lines:
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(oldhash+b'  ');line=newhash+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated))
print('Appended N86/N87; preserved original ledger bytes and every non-ledger manifest pin.')
