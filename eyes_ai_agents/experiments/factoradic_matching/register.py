import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N100'
entry=['N101','Exact factoradic complete83state covering-pair matching and maximum31color design','OBSERVED',
 '28MAXdisjointpairsamong57nonuniversalclasses/833edges;oddcomponentcountingupper28exact. 3universals+28pairs=>31colorscompatible;2k-3<=60=>31MAXforANYtotalkey. All26/27/29/30plannedkeysconstructed/all83statechars27224channels+16000abstractcolorsreplayed;witnessONLYnotmeaning. 1100exhaustivegraphs0..5+100random6..12vsindependentrecursion;literalperm/edges/certificate/key/stream+4mutantsauditPASS6a1f3e56. N100greedyUNKNOWNresolvednotrewritten;N99gibberishunchanged. Full1036/hashretained/0.094s/noLMfits/targetkey/plaintext/solution.',
 'experiments/factoradic_matching/RESULTS.md','Fresh complete83state planted recovery for validity-coupled language inference, equal-budget controls and frozen retrospective suffix evaluation; not compatibility or toycolors as historical mechanism/decodedmessages.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N101 registered; prior ledger bytes and other manifest pins preserved.')
