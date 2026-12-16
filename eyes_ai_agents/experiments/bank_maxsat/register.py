import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N106'
entry=['N107','Whole unknown repeat-rank support core-guided MaxSAT bank recovery','OBSERVED',
 'FIRSTfreshoriginal+conjugateUNKNOWN_INTERRUPTED/no model180.016/180.012compute/180request;corecost7ONLYnotcertifiedbound/exclusion;6laterUNRUN/noactualadmission. RC2Minisat22python-sat1.9.dev17/nohints/defaults/all164rankflags+82banks/44625vars168255hard164soft/binarybalancedadders/identicalformula4f7d5ca1. Normalexit0reaped182.442/182.320processs/no240kill. Independentgate/fulladder/ripple/counterleaf/rankimplication/completeCNF+softreplay/575popcounts48circuits64tinyall8bankoptima/64regenerations8288physicalcells4fixedbankSAT/PHP20nativeinterrupt/twoactualpayloadnegatives3damagedartifactauditPASS0b33f60d. No native fullsizecore/opt/UNSATproof;givenHrepeatonly/noq/firstevents/language/Noitakey/solution.',
 'experiments/bank_maxsat/RESULTS.md','Independent construction/identifying evidence or substantively different joint inference; not corecost as minimum/exclusion, more seeds/runtime on unchanged encoder, or known-bank SAT correctness as recovery.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N107 registered; prior ledger bytes and other pins preserved.')
