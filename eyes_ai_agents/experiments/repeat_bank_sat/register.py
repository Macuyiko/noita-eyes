import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N103'
entry=['N104','Exact given-center repeated-token bank and signed-rank support SAT relaxation','OBSERVED',
 'FIRSTfreshoriginal+conjugateUNKNOWN/noincumbent180.021379/180.015859nativewallREQUEST180/1worker/infinitydet;reported134.652515/134.859011detNOTcap;264134/264272branches70665/70803conflicts. Bothnormalexit0reaped182.157/182.171s/no240kill;6laterUNRUN/notexcluded/noactualadmission. 64freshbalancedk20..41/fullspan26sourcesBEFOREfits/53eligible83coverage/FIRST0,2,3,4selected. EXACTrepeat-onlybank+<=26signedrankpalette/669sourcevars847constraints/NOq/order/firstevents/alignments/S/truth/suffixinput/HGIVEN. Original+controlprotosidentical/notindependentreplications. 64tinyall8bankoracles+4fixedtruthSAT+64regenerations8288physicalcells/twoactualworkerpayloadnegatives/3damagedartifactauditPASS25dd1934. Unknownnotexclusion/noactualkey/letters/meaning/solution;N91/N95unchanged.',
 'experiments/repeat_bank_sat/RESULTS.md','Independent construction evidence or coordinated inference with identifying information and fresh recovery; not smaller source variable count as causal performance/identifiability, UNKNOWN as exclusion, or more seeds/time on unchanged model as success.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N104 registered; prior ledger bytes and other manifest pins preserved.')
