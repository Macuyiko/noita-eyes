import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N94'
entry=['N95','Sorted selector-alphabet coordinated model with fresh explicit83coverage conditioning','OBSERVED',
 'STAGE1FAILED:prespecifiedFIRSTfreshoriginal+conjugatebothUNKNOWN/noincumbent180.023862/180.022666wallREQUEST180/1worker/infinitydet;reported244.546/244.543detNOTcap;436025branches6367/6364conflicts/normalexit0reaped182.250/182.248s/no240kill. SixlaterfitsUNRUNnotexcluded/all4fixedHgateFALSE/noactualadmission.26sortedintegerselectoralphabet/indices equivalentatmost26supportbypadding;firstsource5395explicitvars/native41597BooleansNOTcausalspeed/recoveryproof. BEFOREfits64fullspancandidatesgeneratedandhashretained,FIRST83traincoverageeligible0/1/3/4selected;nooutcomeselection/oldplantreplacement.1334paddingoracles64tiny4freshfixedtruthSAT+64candidateregeneration8288known-keycells/exactderivative/runtime/process/stage/3artifactnegativeauditPASS7d53324c. Noq/S/suffix/plantseedtocipherworker,Hgiven/noalignments. UNKNOWNnotexclusion/noletterfit/meaning/solution.',
 'experiments/sorted_selector/RESULTS.md','Independent construction/identifying information or substantively coordinated inference; not more seeds/time or variable-count/native-size changes as N95success, conditioning sources after outcome, unused filler support as plaintext, or unrun sixfits as exclusions.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N95registered;priorledgerbytes/otherpins preserved.')
