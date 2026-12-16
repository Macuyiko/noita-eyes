"""Append the reviewed narrow result, preserving all existing ledger bytes."""
import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parents[1]
receipt=json.loads((P/'check.json').read_text()); assert receipt['status']=='PASS'
ledger=R/'ledger.csv'; old=ledger.read_bytes()
assert 'N352' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('Static rawlabel->wholeword/homophonesallowed/noalphabetcap; frozenUnicodewordtokenizer/NFC-lower/Gutenbergbodyallheadings; cachedEN2591-FI45046-DE77905 separately. '
       'BothH0allraw/H1externalraw0; trainraw[H:floor2n/3)/688or679cells/reserve348/preexposedretrospective. '
       'All54actual+54N242controlpaneldomainsEMPTY/9259962eligiblefullpanelstarts/allprefixrepeatconflicts/nojointsearch-timeout-orUNKNOWN/noactualsuffixprediction. '
       'Controlpreservescounts-bigrams-repeat4grammultiplicities/notalllongstructure/onerealization/notpvalue/overlapsnotreplications. '
       'Twofresh83wordplantedmaps/fullninepanels/alltrueoffsetsretained/696suffixwordsrecovered; tinyexhaustive-negativechecksPASS. '
       'Independentcharscannernormalization/directALLcertificates+16684syntheticstarts/fullkey-freeze-suffixreplay/hashPASS. '
       'Exactsource-tokenizer-staticword-framingscopeONLY/notallGrimm-language-wordciphers; noPTkeyorsolution. Fullsole1036unchanged/raw0basedheaderinclusivehalfopen/sourcewordoffsetsnamed. '
       'ResultSHA256='+receipt['result_sha256'])
buf=io.StringIO(newline=''); csv.writer(buf,lineterminator='\n').writerow(['N352','Static whole-word passage search in three cached Grimm collections','OBSERVED',scope,'experiments/wholeword_grimm/RESULTS.md','Independent source or mechanism evidence; not more source editions/tokenizers/cribs after this negative, or static-source failure as a general word-cipher exclusion'])
assert old.endswith(b'\n'); new=old+buf.getvalue().encode(); ledger.write_bytes(new); assert new.startswith(old)
manifest=R/'SHA256SUMS.txt'; text=manifest.read_text(); updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text)
assert n==1; manifest.write_text(updated,encoding='utf-8',newline='\n')
print('Recorded N352')
