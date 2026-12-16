import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
receipt=json.loads((H/'check.json').read_bytes());assert receipt['status']=='PASS' and not receipt['gate']
assert sha((H/'result.json').read_bytes())==receipt['result_sha256'] and sha((H/'check.py').read_bytes())==receipt['checker_sha256']
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N375' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('N370twoorientationF166homophonicmaps/raw0external/English27uppercase-space/newN374TRAINEDdense5grambyte-mean*entropyheuristic/NOTfullAZdecryptobjective. '
       'Freshnaturalprosefinal20offset39000-42000seeds375001-2/noresampling/160trainingtypesboth. 8starts32sweeps166typesall27coordinateconditionalheatbathT2to.02/retainalltestedbest/2294784candidates. '
       'BothrecoverygatesFAIL29-54of348vs314required/actual-controlUNRUN/UNKNOWNfamilyNOTexcluded. Selectedtrain564.565-573.837vsTRUE688.576-690.277postselected/no_refit=>optimizationfailureonthesefixtures/notcipherexclusion. '
       'Independent560retainedmaps/32objectives216conditionalentries/1036physicalorientations/2072sourcecarrierrawcells805phasecontrolatoms-sourceRNG-freezes-selection-output-metrics-hashesPASS/notallstochasticdraws-globaloptimum. '
       'FrozenN370phasepreservingcontrolcounts-bigrams-endpoints-repeated4grams/fivegramsdiffer/noPvalue. '
       'Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/type2v+rawparity/train679reserve348/noPT-key-language-mechanism-solution. '
       'ResultSHA256='+receipt['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N375','Trained fivegram conditional recovery for two orientation homophonic maps','UNRESOLVED',scope,'experiments/orientation_fivegram/RESULTS.md','A substantively new coordinated inference strategy or independent structural restriction; not changed temperatures/starts/alphabet/weights after these failed fixtures, or actual scoring despite gate failure'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N375')
