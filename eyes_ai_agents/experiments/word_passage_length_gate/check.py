"""Direct source length gate; no word-map or passage fitting."""
import csv,hashlib,html,io,json,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
sb=(ROOT/'experiments/book_source/resources/common.csv').read_bytes();assert sha(sb)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
reader=csv.reader(io.StringIO(sb.decode('utf-8-sig'),newline=''));header=next(reader);en=header.index('en');fields={row[0]:row[en] for row in reader if row and ('book' in row[0].lower() or 'tablet' in row[0].lower())};assert len(fields)==63
def count_words(text,apostrophe):
    text=unicodedata.normalize('NFC',html.unescape(text)).lower().replace('\\n','\n').replace('\\r','\r').replace('\\t','\t')
    text=re.sub('<[^>]*>','',text).replace('\u2019',"'")
    i=0;count=0
    letter=lambda c:'a'<=c<='z'
    while i<len(text):
        if not letter(text[i]):i+=1;continue
        count+=1
        while i<len(text) and letter(text[i]):i+=1
        while apostrophe and i+1<len(text) and text[i]=="'" and letter(text[i+1]):
            i+=1
            while i<len(text) and letter(text[i]):i+=1
    return count
counts={str(ap):{n:count_words(text,ap) for n,text in fields.items()} for ap in (False,True)}
oldbytes=(ROOT/'experiments/word_units/result.json').read_bytes();old=json.loads(oldbytes)
assert counts==old['field_word_counts']
records=[]
for mode,inventory in counts.items():
    maximum=max(inventory.values());longest=[n for n,v in inventory.items() if v==maximum]
    for h in (0,1):
        requirements={n:len(row)-h for n,row in rows.items()}
        impossible={n:need for n,need in requirements.items() if need>maximum}
        assert set(impossible)=={'E2','E3','W3','E4','W4','E5'}
        records.append(dict(apostrophe=mode,h=h,maximum_field_words=maximum,longest_fields=longest,requirements=requirements,panels_without_any_length_eligible_within_field_passage=impossible))
result=dict(corpus_sha256=sha(cb),source_sha256=sha(sb),prior_word_counts_sha256=sha(oldbytes),code_sha256=sha(Path(__file__).read_bytes()),
            source_fields=63,counts=counts,records=records,
            scope='One raw trigram per source word; whole panel fits a contiguous passage within a SINGLE one of the pinned63Englishbook/tabletfields, same frozen two tokenizations, h0orh1. No concatenation, silent tokens or phrase compression. Exact length exclusion only; not general logography/word ciphers or meaning.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(maximums={k:max(v.values()) for k,v in counts.items()},h1_impossible=records[1]['panels_without_any_length_eligible_within_field_passage'],source_fields=len(fields))))
