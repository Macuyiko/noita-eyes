"""Reviewed append of N90; no other manifest pin changes."""
import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';old=p.read_bytes();pins=m.read_bytes()
rows=list(csv.DictReader(io.StringIO(old.decode())));assert rows[-1]['id']=='N89'
entry=['N90','Finite window-subset and explicit header/identity scope map for parity obstruction','OBSERVED',
 '2324conditions=4full/bodyXforbid/allowpoliciesX7nonemptyA/B/CsubsetsX83H. ALL3wordsCERTIFIEDobstructedunderALL4policies;bodyA+Balsoall83obstructed;fullA+B9/10Hparity-uncontradicted. No singlewordparitycontradiction;NONCONTRADICTEDnotkey/feasibility. Sourcecap30NO-WINDOWfamilyNOTexcluded.32freshdegree5positives/224subsets+8356exhaustivecompatiblephysicalkey-subsetchecks/no-windowablation/3badcertsPASS. Inverseownership/graph/setXOR/integerparityaudit11c613fc. Normalexit0/3.316sunder120/no native/key/order/letters/suffixfits. Full1036retained/full946/body937/90suffixunused;allwordsUNPROVEN/retrospective/sameagentnotexternal. N89scopeunchanged/nohistoricalmechanism/solution.',
 'experiments/window_scope/RESULTS.md','Separately calibrated inference without unproved joint word assumptions or independently justified different mechanism; no rescues by header/identity alone for all3words, noncontradicted parity as key, or broad deck/language exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);new=old+buf.getvalue().encode()
before=hashlib.sha256(old).hexdigest().encode();after=hashlib.sha256(new).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(before+b'  ');line=after+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==old and m.read_bytes()==pins
p.write_bytes(new);m.write_bytes(b''.join(updated));print('N90 appended; prior bytes and other pins preserved.')
