import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_N196_BOUNDED_ASSET_EXTRACTION' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py') and a['literal_callers']==0 and a['animation_frames']==1
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N195'
scope='BoundedcurrentWAK exactN157binarypath data/particles/eye.xml=>323byteSprite/one11x11PNG124bytes/oneframeexplosion/offset5.5/wait.02/loop. No5-directiontable/key/plaintextprovided; asset-to-wallEyesrendererLINKUNPROVED. Exactcasepath0matchesALL5566.lua-xml-csv-txt payloads11200144bytes/NOTglobalgeneratorabsence/dynamiccompilednamesuntested. All14745indexbounds+copiedbytes/XML/PNGdimensions/source-codehashes independentlychecked/producer-checker0/no missing-caps-truncation. N157UNKNOWNunchanged/no game-Lua-DLLexec/installwrites-network-cipherfit-exclusion-language-meaning-solution. Currentinstalledassetnotauthenticatedhistoricalcreator/full1036solecorpusunchanged. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N196','Exact packaged Eye-named sprite and bounded literal-reference inspection','OBSERVED',scope,'experiments/eye_asset_bundle/RESULTS.md','A separately justified direct construction reference or different calibrated inference; not sprite filename/appearance as cipher connection, exact-path miss as no encoder, or repeated broader keyword scans as new independent evidence.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N196: single-frame asset, no established cipher-construction link.')
