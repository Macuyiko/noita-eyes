import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N105'
entry=['N106','Finite low-rank presence enumeration and exact binary count bank propagation','OBSERVED',
 'BLINDFIRSTfreshoriginal+conjugateFAILED:no candidate/all256patterns24conflictCERT232UNKNOWN_UNEXPLORED>12bits/ZEROcompletebankevaluations/6laterUNRUN/noactualadmission. m4/12completionlimitfrozen;notallbanksrejected/notfamilyexclusion/no120or150timeout/0.172and0.163fitseconds/normalexit0reaped. SeparateOLDN105ORACLEranksets give source0/2/3ALL82forced+onevalidbank, independentlycertifiedCONDITIONALuniqueness;source1with78bitsUNKNOWNnotnonunique.4096tinyall8physicaloracles/2512conflicts/64freshcandidate regeneration8288physicalcells/proofstep+bank+payloadmutants/twoactualworkernegatives auditPASSc8f102c5. Conjugateabstracttrajectoriesidenticalnotindependentreplications. Full1036integrity/shapes946prefix90suffix/noq/firstevents/unknownH/letters/key/solution.',
 'experiments/low_rank_banks/RESULTS.md','Substantively coordinated full unknown-rank-support inference or independent construction evidence; not larger low-rank cutoff as rewritten success, unknown branches as exclusions, or privileged uniqueness as Noita identification.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N106 registered; prior ledger bytes and other pins preserved.')
