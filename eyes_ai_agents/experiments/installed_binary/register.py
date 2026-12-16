import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N114'
a=json.loads((HERE/'audit.json').read_text());assert a['status']=='PASS_LOCAL_BINARY_TRACE' and a['word_pairs']==150 and a['trigrams']==1036 and len(a['negative_checks'])==3
entry=['N115','Bounded installed-executable static Eyes storage operand extraction','OBSERVED',
'LOCALnoita.exeSHA256808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd containsALL9arrays150words3194tokens1036symbolsEXACT. OwnstaticcollectorNOexpectedwordfill;independentrawC7/branch/LEA/PUSH/CALL/JMPgrammarALL300logicalfields297uniqueMOVs+base7+greedyboundaries+corpusPASS/3actualmutants.64synthetic9casefixtures6185pairs/128truncnegativesbeforeactualextract.4378byteprologue-firstret/1049insns/7549uniquewindowbytes<=36KiB. Capstonepackage5.0.9binding5.0.7core5,0,1280recorded;noCapstone/producerimportinaudit. Devexecomplete representationNOTlocatedunderfixedscan/notexcluded. Localunsignedmetadata/detoursectionsoriginUNKNOWN/notpristinedepot/originalbuildauth. Helper/caller/worldplacement/authorcipherNOTproved;no83deck/RNG/key/language/plaintext/solution. AuditSHA256'+hashlib.sha256((HERE/'audit.json').read_bytes()).hexdigest()+'.',
'experiments/installed_binary/RESULTS.md','Authenticated pristine depot/construction evidence or separately frozen relevant caller/renderer trace; installed storage agreement alone does not establish historical cipher, authoring algorithm, triangle grouping or key.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N115 local-binary trace recorded; full puzzle unsolved.')
