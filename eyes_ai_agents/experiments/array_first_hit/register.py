import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_FIRST_HIT_AUTOMATON_AND_MINIMAL_MODEL_EXCLUSION' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['sources_sha256']==sha(P/'sources.json.gz')
assert r['actual']['status']=='EXCLUDED_FIRST_HIT_HALL' and r['actual']['hall']=={'labels':[34],'slots':[],'deficiency':1} and a['physical_words']==19296 and a['positive_known_key_cells']==33152 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N139'
entry=['N140','Initial first-hit slot-domain and Hall exact exclusion of unchanged N139 local array model','OBSERVED','EXCLUDEDONLYN13957active26holds/fixedp0..25/emitA[p]-swapH[p]-rotateactiveleft1/commonANYreset/ordinaryfirst/all83distinct. MinimalactualcertificateW3[0]=34/W2[26]=34firstinW2:initialr0..25neverusedbefore26=>onlyrotation=>r-26mod57in31..56/notoutput. No crib/plaintextequality/keyguess. Prefix7emptydomains34/36/50/63/76/77/80/Hall{34}->empty;all16equivalentrenamingsalsoexcluded/NOTstatnegative. Independentone-tokenautomaton+literalphysical19296words95472cells73104firsthits/32tiny3840keys/32fresh33152knownkeycells/all17matching-Hallcerts/minimaltwocoordinates/3damagesPASS. No unknownkey/actualfits/nativecaps;N139oldUNKNOWNpreserved/newproofALLqexcludedONLYstatedscope/publicArrayNOTblanketexcluded. Full1036unchanged688prefix348unusedsuffix/nohistoricalkey-language-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.','experiments/array_first_hit/RESULTS.md','Independent construction/evidence for distinct model; no further unchanged N139search, window/step/reset/header retuning as rescued result, matching survival as full compatibility or local completed-array exclusion as whole public-proposal exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N140 scoped all-initial-key exclusion recorded; puzzle remains unsolved.')
