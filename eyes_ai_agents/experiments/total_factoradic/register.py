import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N99'
entry=['N100','Fixed factoradic H2coset complete83state encoder design necessity','OBSERVED',
 '3universalclasses1/4/5;1007coverpairs;ONElexgreedy19disjointpairs;ALL26/27/29/30UNKNOWNconstruction/notmaximumorexclusion. All608frozenN99restart+8sourcekeysNONtotal;4selectedactual113/122/102/119deadstatecharpairs. NewarbitraryworddesignpriorNOTobservedNoitarequirement/finitedecoderrefutation. OriginalStopIterationbeforeoutputpreserved;recorderSAMEgraph+previouslyunrundiagnostics/constant1colorvalidatoronly. Independentliteralcoverage/616keysPASS44003966;tautologicalemptyguarddisclosed/actualencoderrejectionsupplementPASS399c126c. Full1036/hashretained/noLMfits/keyreselection/text/solution.',
 'experiments/total_factoradic/RESULTS.md','Exact complete-key construction/packing and freshly calibrated83state inference, or independent mechanism evidence; not greedy failure as exclusion, arbitrary-word totality as historical fact, or invalid120state calibration as83state recovery.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N100 registered; prior ledger bytes and other manifest pins preserved.')
