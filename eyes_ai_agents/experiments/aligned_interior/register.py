"""Reviewed N81 ledger append, keeping all earlier bytes and pins."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';old=ledger.read_bytes();assert b'N81,' not in old and old.endswith(b'\n')
audit=json.loads((Path(__file__).parent/'results/audit.json').read_text())
assert audit['status']=='PASS' and audit['admitted'] is False
manifest=ROOT/'SHA256SUMS.txt';original=manifest.read_bytes();before=(hashlib.sha256(old).hexdigest()+'  ledger.csv').encode()
assert original.count(before)==1
row=['N81','Conditional equal-selector-block interior-insertion full-key recovery capability','OBSERVED',
     'ALL4GATEFAILED:plant0prefixcoverage81/no replacement;3fresh83coveragecopy-template plants UNKNOWN/noincumbent at600wall300det with99HYPOTHESIZEDselectorwordequalities/split946train90suffix. Native600.052287/600.076163/600.071423secs;683937/1036306/708305branches;3concurrentone-workerprocessesexit0reaped/1812.957280sumprocessSecs/notwallCPUmeasure. Original N79builder/allinsertdepths mirror/cap26/excludecenter/ordinaryfirsts;noN79N80successrewrite. 32tiny24deckx4depthoracles16SAT16UNSATPASS. Independentgraph/inverseposition/sourcekey4144cells396pairedoccurrences/input/native-artifactgateauditPASSdb27c8ec+2realpayloadnegatives;NOTnativebranch/protoconstruction/globalproof. Zeroablation/Noitacipher/letterfits/HTTP/foreignexecution/exclusion/meaning/solution. CopytemplatesTRUEonlyinplants;rawtargetisomorphsNOTprovenplaintext/selectoridentities.',
     'experiments/aligned_interior/RESULTS.md',
     'Calibrated coordinated inference or explicitly exploratory independently verified candidate generation preserving failed capability and conditional assumptions; not more timeout/seed/gate changes as N81success, copied window hypotheses as observations, mechanical compatibility as historical key, or UNKNOWN as exclusion.']
s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n').writerow(row)
new=old+s.getvalue().encode();ledger.write_bytes(new)
after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv';manifest.write_bytes(original.replace(before,after))
assert ledger.read_bytes().startswith(old) and manifest.read_bytes().replace(after,before)==original
print('PASS: N81 appended; original ledger and other pins unchanged.')
