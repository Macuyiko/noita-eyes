import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N93'
entry=['N94','Exact unconditional affine token-selector encoding and first exposed fixed-H pair probe','OBSERVED',
 'Exact2expressionN93derivative:repeat slot=k+1+d-sum(leftD)-(d+2)leftb;first=p_b+h(1-leftb)-sum(beforeP,b).Integerwitnessesequivalent/notrawnumericlaw.7776degree4traces31104cells+64nativeoracles+4fixedtruthSAT/4144cellsPASS. ByteidenticalFIRSTN93plant0original/conjugateinput/source/seed/cap26/H/fullspan/nocopies;bothUNKNOWN/noincumbent180.038107/180.051275native180REQUEST1worker/infinitydet;reported299.548/300.074detNOTcap.178164/178173branches4447/4459conflicts/normalexit0reaped182.413/182.424s/no240kill. Same4516explicitvars/conjugateprotosidentical;2vsold4concurrencyNOTcausalspeedtest. Independentscalar/inverseownership/exactdiff/source/process/runtime/inputauditPASS5e0bab19. NOlaterplants/refits/actualadmission/letterfits/exclusion/solution;N93ALL4failedunchanged.',
 'experiments/affine_token_slots/RESULTS.md','Substantive coordinated inference/identifying constraints or independent construction evidence; not further seeds/runtime or affine source equations as recovered banks/raw numeric linearity/plaintext, exposed-pair compatibility as ALL4/unknownH admission, or UNKNOWN as exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();oldhash=hashlib.sha256(before).hexdigest().encode();newhash=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(oldhash+b'  ');line=newhash+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N94registered;priorledgerbytes/othermanifestpins preserved.')
