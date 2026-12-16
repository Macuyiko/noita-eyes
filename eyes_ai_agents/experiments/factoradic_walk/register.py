import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N97'
entry=['N98','Exact factoradic rank-as-state small-operator multiplication and conjugation body necessities','OBSERVED',
 'EXACTSCOPEDFAIL:R/Linternalbodyprefix928pairs force119/118distinctoperators>30;FIRST31sourcecertseach/headerinitialindependent. Bothfullsupport119=allnonidentityautomaticallyno-doubles. Directconjugationcycletypeschangeall9already66->5;notgeneralS5/homophonic/readout/languageexclusion.16globalbijectionsfix9headers+66/5 preserveALLrawpatterns;R/L118-119alsofail/CcertPINNEDsozerosensitivity/not16replications. PREDECLAREDrightoperatorH={I,W1rank80}rightcosettransform60classesretainedNOTletters/key.12freshR/L/Cknown-keyplants12324bodycells/exactops+90suffix/invariance+S3controls/literalsource/cycle/stream/3damagedartifactauditPASS3cc553ef. Source-exposed119claimnotblind;full1036retained1027body937train928internal90suffix/0.046s/no native/LM/keyfits/solution.',
 'experiments/factoradic_walk/RESULTS.md','Separately calibrated explicit operation-alias/homophonic mechanism or independent header/body consequence; not unknown initialstate to repair internal31operator certificate, identityabsence as new signal, H2classes as plaintext, or failure of these laws as allfactoradic exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N98registered;earlierledgerbytes/nonledgerpins preserved.')
