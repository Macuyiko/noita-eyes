import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N104'
entry=['N105','Paired oracle bank-count versus prefix-rank-set given-center repeat-channel diagnostic','OBSERVED',
 'PRIVILEGEDretrospectiveSAME4N104sourcepairs/notblind:countD8UNKNOWN60s;truePREFIXsignedranksetP8SAT0.0031-0.0265s;bothDP8SAT0.0028-0.0286s. All16P/DP82/82banks+ALL428/406/423/427prefix66/70/60/65suffixrepeatcodescorrect;90%suffixsupportgatespass.16blockedbanksnativeINFEASIBLEONLY/notindependentUNSATproof/noalternativekeyselection. DirectknowndomainvsunknownusageencodingALSOchanges/noencoding-onlycausality.192tinyall8bankoracles60SAT132UNSAT+60blocked20altwitnesses/8288physicalcells/twoactualpayloadnegatives/3damagedartifactauditPASS0f1120a8.24primary16alternativenative/normalexit0reaped/no100kill/protosconjugateidentical/notindependentreplications. H/count/gauge/paletteoracleinformationNOTcipherobservations/Noitakey;N104failureunchanged/noactualfits/firstevents/order/letters/solution.',
 'experiments/bank_information/RESULTS.md','Joint unknown rank-set inference with bank propagation and fresh planted recovery, or independent construction evidence; not oracle aided recovery as unknown-key admission, source-specific native uniqueness as a general proof, or supplied ranks as ciphertext observations.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N105 registered; prior ledger bytes and other pins preserved.')
