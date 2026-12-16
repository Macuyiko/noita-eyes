import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((HERE/'results/audit.json').read_text());index=json.loads((HERE/'results/index.json').read_text());assert a['status']=='PASS_SCOPED_CAPABILITY_AUDIT' and a['index_sha256']==sha(HERE/'results/index.json') and a['code_sha256']==sha(HERE/'check.py')
assert a['fits']==2 and not a['capability_gate'] and a['actual_fits']==0 and index['performed']==['plant0','plant1'] and len(index['unrun'])==6
for n in index['performed']:
    r=json.loads((HERE/'results'/n/'result.json').read_text());assert r['fit']['status']=='UNKNOWN' and r['fit']['q'] is None and r['exitcode']==0 and r['reaped'] and not r['kill_requested']
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N127'
entry=['N128','Fixed114 community input-ring unknown83output-order exact CP recovery capability','OBSERVED','FIRST2freshplantsUNKNOWN/noq at300nativewallREQUEST(300.053372/300.053221);82/83and83/83prefixcoverage/noresampling. Remaining2original+4conjugateworkersUNRUN/ZEROactualfits. Shared629/631edgegapencoding:unknownq83AllDiff/d=qcur-qprev+83b/inputpositionmod114/d<=backwardgapGdest;fixedCOMMUNITYliteralring37chars/Gmax66NOTNoitakey. OneCPworker/seed128/infinitydet;3482061branches16232conflicts;bothnormalexit0reaped304.094/308.153processs/no360parentkill;launcher!=workerPID. Independent9316validwords27948cells1146gap/32exhaustiveqoracles(5SAT27UNSAT)/8288givenkeycells/4canonicalconjugacies/inputprocessgatehash+3damagesPASS. TinyhalfplantsetupERROR12of16outside<3moveclass/notpositive;4valid/unchangedoraclestatuses/generatorpreserved. PostfreezeGIVENtruth27272domains21564serializedconstraints5504prefixcells+3damagedassignmentsPASS/noSolve-hint-retry=>missedexistingsolutionsNOTexclusion. ToyRTTIinspectionerrorpreserved/noexperimentchange. Full1036unchanged/retrospective688prefix348suffix/no actualkey-language-meaning-solution/N126unchanged. AuditSHA256'+sha(HERE/'results/audit.json')+'.','experiments/known_ring_order/RESULTS.md','Substantively different identifying information or calibrated inference; not longer CP budgets/seeds, supplied truth as blind recovery, numeric-order exclusion as arbitrary-order exclusion, or tiny out-of-scope cases as positive plants.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N128 blind recovery gate failure recorded; no actual fits/exclusion/solution.')
