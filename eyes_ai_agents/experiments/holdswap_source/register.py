import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads((P/'report.json').read_text());assert r['status']=='ORIGINAL_PROPOSAL_FOUND_EXECUTABLE_SEMANTICS_INCOMPLETE' and r['code_sha256']==sha(P/'record.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and len(r['claims'])==7 and r['damaged_claims_rejected']==3 and len(r['queries'])==6 and len(r['unique_url_opens'])==5 and r['source_chains']==1
assert all(sha(P/name)==digest for name,digest in r['source_caches'].items())
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N136'
entry=['N137','Original Holdswap Array mechanism proposal and surrounding source recovery','OBSERVED','OriginalPerseusSteamcomment16/renderedAug3,2025found;N131originalURL+swapPARTNERresolved(per-plaintextbox). Rotationplususedsymbolswapexplicit;Arrayinitiallayout/activeplaintextmapping/rotationamount-schedule-extent-order/formalemission-decoder/resetSTILLINCOMPLETE/no executable found. SeparateSINGLEHoldswap82+1notArraypartition. PriorcommentsincludeDIFFERENTsimplesmilerletterrotation-wordpermutationIDEA/notrecipe/developerclue. Sixqueries5explicituniqueURLattempts(2pages3UNKNOWNtoolaccess)+samepageclick/read/5opensunused. Fourrenderedcaches/notrawHTTP-historyauth/initialsearchuncached;7URLliteralcontext-hashclaims3damagesPASS/notsemanticcipherproof/ONEsourcechain. Sourcegroup-S83-corruption-probability-cribclaimsNOTadopted. No fit/foreignexec/contact/key-language-meaning-familyexclusion/solution/full1036unchanged. ReportSHA256'+sha(P/'report.json')+'.','experiments/holdswap_source/RESULTS.md','Concrete original executable recipe/construction evidence or separately frozen explicit NEW rotating-hold hypothesis; not invented missing semantics as sourced, single-box partition as Array truth, repeated language renders as independent confirmation or source cribs as ciphertext observations.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N137 original proposal recorded; initialized cipher/puzzle unresolved.')
