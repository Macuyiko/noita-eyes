import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS_SOURCE_BINDING_AND_SCOPE'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N358' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('BoundedORIGINALLymmwikiGAK-XGAK-definitionlookup/currentdiscussionrecipequestion notdeveloperprovenance-statusrefresh. '
       'Fourfrozenqueries/fivedistinctprimarypages-6opensinclDeckrepeat/Home-GAK-XGAK-Deck-NoDoubles/displayed2025dates-notnew2026specificencoder. '
       'XGAKfixedperinputpermutation+outputhead/reusedupdatesallowed; GAKformalclass+Deckpermute-then-top/missingactualEyesgenerators-heads-alphabet-initialization-language. '
       'DefinitionsconsistentN357scopeNOTactualmechanism-key-plaintextidentity-validation/S83nottransitionrecipe/sorteddecklabelgaugeNOTnumericinitialkeyknown. '
       'Secondarytrackersnotadopted/no sourceexec-rawHTTP-commitauth-login-Discord-contact-post-headrefresh/fiveRENDEREDtoolstringshashbound only. '
       'Oneoptionaluserquestionforspecificrecipe/noassumedreply-orblock/budgetterminal/no broadfollowonhunt. '
       'IndependentURL-date-textanchor-cachehash-count-scopePASS/notverificationofallwikitheorems; fullsole1036hashcheckedUNUSED/noLM-crib-key-cipherfit-forecast-language-solution/globalabsenceclaim. '
       'ReceiptSHA256='+check['receipt_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N358','Original community GAK-XGAK transition definition and missing recipe boundary','OBSERVED',scope,'experiments/community_xgak_definition/RESULTS.md','A specific original encoder/shuffle recipe or independently new construction evidence; not more general-definition/status refreshes, S83 as a complete key mechanism, or missing parameters as proof none exist'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N358')
