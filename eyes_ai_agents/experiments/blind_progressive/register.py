import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'run.json').read_text());pf=json.loads((P/'preflight.json').read_text())
assert a['status']=='PASS_SOURCE_REPLAY_AND_FIRST_SERIALIZED_MODEL_AND_RESULTS' and a['run_sha256']==sha(P/'run.json') and a['code_sha256']==sha(P/'check.py') and r['code_sha256']==sha(P/'run.py') and pf['protocol_sha256']==sha(P/'PROTOCOL.md')
assert len(r['results'])==1 and r['results'][0]['status']=='UNKNOWN' and r['results'][0]['key'] is None and not r['gate_pass'] and a['source_cells']==8288 and a['first_model_constraints']==75872 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N133'
entry=['N134','Blind fixed+1 progressive arbitrary shared support and per-panel base Boolean recovery capability','OBSERVED','FIRSTfresh26residueplant UNKNOWN/no candidate at180.0081269native180REQUEST/183.856795parent/normalexit0reaped;remaining3original+4conjugatesUNRUN/ZEROactualfits. Arbitraryq83/sharednoncontiguoussupport<=37/separatepanelbases/q0=beta0=0/allfirstordinary;minsupport/noinheritedpins-hints. 11676Booleanvars75872constraints/10996373branches2330822conflicts/bound3NOTrecoveredsize. 16tinyexact8SAT8UNSAT/6914rotations/zero-limitUNKNOWN;8givenkeysserializedcompatibleNOTrecovered. Independent8288sourcecells1920tinygaugedkeys/COMPLETEfirstserializedmodel-objective-domain-clauses/witness/3damagesPASS. Alloriginalprefixescover83labels/full1036lengths/688prefix348suffix;noletter-language-meaning-key-solution/familyexclusion. AuditSHA256'+sha(P/'audit.json')+'.','experiments/blind_progressive/RESULTS.md','Independent identifying evidence or substantively different calibrated inference; not more time/seeds for failed native recovery, inherited unverified pins, compatible witnesses as recovered keys or UNKNOWN as progressive-family exclusion.']
b=io.StringIO(newline='');csv.writer(b,lineterminator='\r\n').writerow(entry);after=before+b.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N134 recorded; blind recovery gate failed, cipher unresolved.')
