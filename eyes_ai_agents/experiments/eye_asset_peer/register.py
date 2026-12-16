import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_CLOSED_GATE_BYTE_ADDRESS_AUDIT' and a['damage_cases']==3 and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
assert not r['gate'] and r['total_cached_code_bytes']==5120 and not r['dev_callers']
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N156'
entry=['N157','Exact eye-particle asset pointer and post-unpacking helper peer gate','OBSERVED','UNKNOWN sourcehelper0x61ec60 noassetoperand/64reachableinstructions28fields;exactasset1occurrence1rawpointerEACHimage/no nearest55-8b-ecwithin2048/NOqualifiedentry. GateCLOSED/devcalleracquisitionUNRUN/notabsence. 5120cachedbytes/fixedbudget/noalternates-fingerprintretune-recursion. IndependentPE/allliteralpointerinventories/prologue/cache/operandbytes-CFGedges/sourceE8arithmetic/syntheticPE-return-branchfixtures/3damagesPASS/notnormalinstructionindependentdecode-semantics-runtime. N121unchanged/N122N147sameSAVEstringchain/N150AESclassificationpreserved/userprovidedformatagrees-notindependentEyeskey. Full1036unchanged/noactualfit-key-language-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.','experiments/eye_asset_peer/RESULTS.md','Different independently frozen construction evidence or calibrated inference; not closed peer gate as function or authoring algorithm absence, save keys as Eyes clues, or relaxed postfailure fingerprint.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N157 UNKNOWN peer mapping; no absence claim.')
