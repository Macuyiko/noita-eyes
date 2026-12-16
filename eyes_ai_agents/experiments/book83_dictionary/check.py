import csv,hashlib,html,io,json,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text())
for name,h in r['dependencies'].items():assert sha((R/name).read_bytes())==h
source=R/'experiments/book_source/resources/common.csv';reader=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));header=next(reader);assert header.count('en')==1;column=header.index('en');fields={}
for row in reader:
    if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[column]
assert len(fields)==63

def scan(text,apostrophe):
    s=unicodedata.normalize('NFC',html.unescape(text)).lower()
    s=s.replace('\\n','\n').replace('\\r','\r').replace('\\t','\t')
    s=re.sub('<[^>]*>','',s).replace('\u2019',"'");out=[];i=0
    while i<len(s):
        if not 'a'<=s[i]<='z':i+=1;continue
        j=i+1
        while j<len(s):
            if 'a'<=s[j]<='z':j+=1
            elif apostrophe and s[j]=="'" and j+1<len(s) and 'a'<=s[j+1]<='z':j+=2
            else:break
        out.append(s[i:j]);i=j
    return out
assert scan("Don't don’t <b>bird</b>\\nEGG",True)==["don't","don't",'bird','egg']
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
counts={};expected=[]
for apostrophe in [False,True]:
    counts[str(apostrophe)]={}
    for name,value in fields.items():
        words=scan(value,apostrophe);counts[str(apostrophe)][name]=len(words)
        if len(words)==83:
            expected.append(dict(field=name,apostrophe=apostrophe,words=words,table_key_sha256=sha(canonical(words)),output={n:list(map(words.__getitem__,row)) for n,row in full.items()}))
assert counts==r['counts'] and expected==r['candidates']==[] and r['inventory_checks']==126
supplied=r['mechanics']['supplied'];assert len(supplied)==83 and len(set(supplied))<83
assert list(map(supplied.__getitem__,r['mechanics']['codes']))==r['mechanics']['decoded']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],candidate_tables=0,inventory_checks=126,supplied_dictionary_key_sha256=sha(canonical(supplied)),independence='Character scanner versus regex word tokenizer; current source and all counts independently regenerated',scope='No exact full-field83word dictionary in the fixed source pool; not a whole-word cipher exclusion')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
