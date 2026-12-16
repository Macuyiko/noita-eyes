import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N95'
entry=['N96','Bounded current primary-source complete-decoder or construction clue triage','OBSERVED',
 '4frozenwebqueries/4UNIQUEprimarypages/10openrequests including3uncapturedcachedviewsreplayed+captured;retainedJSONstringsNOTrawHTTP/commitbytes. Mvelzel/Hansborr/knownN78trapperlREADMEdisclaimsolve;firstpersonSteampostwithholdsmethod. Noinspectablefulldecoder/authenticatedcreatorconstructioninVIEWEDwindows/notexhaustiveweborrepos/globalstatus. OneUNVERIFIEDfollowuplead:mvelzel dedicatedfactoradic-headerauditlinked/notopenedinN96;READMEclaimsfinitepermutationrelations/graphconditionedenumeration,NOTbodydecode. Remoteagent/resumeinstructionsignored;noclaimfreshnesssinceN78/authorship/independence.7literalURL/hash/contextscopeauditPASSd013de7d. ZEROactualcipher/key/letterfits/foreignexecution/posts/solution;corpus1036unchanged.',
 'experiments/current_primary_leads/RESULTS.md','Inspect exact finite header claim definitions/provenance/selection/controls and independently rebuild if justified; not repoheadline/solvedbadge/AIreportasdecryption, globalabsenceofsolution, or newtheorylist as authenticatedconstruction.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N96registered;priorledgerbytes/otherpins preserved.')
