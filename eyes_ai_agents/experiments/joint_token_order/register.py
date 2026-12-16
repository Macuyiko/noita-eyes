import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';old=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode())));assert rows[-1]['id']=='N92'
entry=['N93','Compact fixed-H coordinated static-token initial-order and bank recovery on full-span keys','OBSERVED',
 'ALL8UNKNOWN/noincumbent/ALL4gateFAILED:4freshfull-spanplants+4samebudgetconjugates;HONLYsupplied/noS/q/wordhypotheses/plantseed/suffix.945/939/944/944uniqueexpressions3321/2915/3296/3313comparisons;plant0source4516varsbutnative159958Booleans/668859branches67620conflicts. 180nativewallREQUEST1worker/infinitydet;observed180.033760-180.159986notexactceiling;8normalexit0reaped182.595-182.810s/no240kill. Prefixcoverage83/80/83/83preserved/noresampling;fullspanNOTfinitecoverageguarantee.64tinyphysicaloracles+4fullyfixedtruthSAT+8288known-keycells/inverseownership/formulas/freshseed/native/source/process/input/3mutationauditPASS8a5077b6;notcompleteencoding/nativebranch/globalproof. Modelconjugateprotosidentical/noactualfits/lettermeaning/exclusion/solution. N94affineencodingseparatetrialnotgatechange.',
 'experiments/joint_token_order/RESULTS.md','Substantively improved coordinated propagation or independent construction evidence; not explicit variable-count reduction as keyability, more wall/seeds as N93success, fullspan as finite83coverage, or UNKNOWN as exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);new=old+buf.getvalue().encode();h0=hashlib.sha256(old).hexdigest().encode();h1=hashlib.sha256(new).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==old and m.read_bytes()==pins
p.write_bytes(new);m.write_bytes(b''.join(updated));print('N93registered;priorledgerbytes/nonledgerpins preserved.')
