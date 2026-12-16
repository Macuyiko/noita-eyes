import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N96'
entry=['N97','Independent finite source-selected factoradic first-symbol group and graph-conditioned enumeration','OBSERVED',
 '2renderedsourcefilesread/noexecution/import/ZIPauth. Canonical9full[0:1]ranks50/80/36/76/63/34/27/77/33 lexS6hypothesis:PNAMEDr/s/rinversegroup8ranks0,6,26,36,50,60,80,86;Qindividuallyfixonly0/group120;East/WestH*gcosets3/1. First2quincoordsfrozen/thirdmultisetpermuted:22680all15120inrange12096distinct;typed6/P136/Q80/P+Q4/FULL2=observation+W2W4swap/ONEclass. Source-selected/exposed/nooutofsample/globalpvalue/bodymetadataauth. Fix0AUTOMATICbelow120;PabstractD4NOTliteralgeomD4/intersection4.720roundtrips13824S4assoc24conjugations+separatelex/literal9!dedup/stream/survivor/3mutationauditPASS060b006c. Checkerweakerassocloopdisclosed/supplementproper2association13824PASS2c8ed077;producerproperalreadyPASS/noresultrewrite. Full1036retained9headersused1027bodyunused/0.055s/no native/key/letterfits/solution.',
 'experiments/factoradic_source/RESULTS.md','Frozen independent body/metadata consequence or authenticated construction evidence with selection-aware controls; not source-selected1/6048asglobalpvalue, abstractD4asliteralglyphrotation, fixed0asevidence, or numerical pattern as header semantics/plaintext.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N97registered;priorledgerbytes/nonledgerpins preserved.')
