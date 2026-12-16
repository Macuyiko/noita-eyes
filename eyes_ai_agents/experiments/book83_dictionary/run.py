import csv,hashlib,html,io,json,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def tokens(text,apostrophe):
    text=unicodedata.normalize('NFC',html.unescape(text)).lower()
    for a,b in [(r'\n','\n'),(r'\r','\r'),(r'\t','\t')]:text=text.replace(a,b)
    text=re.sub(r'<[^>]*>','',text).replace('\u2019',"'")
    return re.findall(r"[a-z]+(?:'[a-z]+)*" if apostrophe else r'[a-z]+',text)

def main():
    assert tokens("Don't don’t <b>bird</b>\\nEGG",True)==["don't","don't",'bird','egg']
    assert tokens("don't",False)==['don','t']
    supplied=['the' if i%7==0 else 'word'+str(i) for i in range(83)]
    assert len(supplied)==83 and len(set(supplied))<83
    assert [supplied[i] for i in range(83)]==supplied and [supplied[i] for i in [0,1,7,82]]==['the','word1','the','word82']
    cp=R/'data/corpus.json';source=P.parent/'book_source/resources/common.csv';corpus=cp.read_bytes();raw=source.read_bytes()
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sha(raw)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    full=json.loads(corpus)['full'];assert sum(map(len,full.values()))==1036
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''));header=next(reader);assert header.count('en')==1;col=header.index('en');fields={}
    for row in reader:
        if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in fields;fields[row[0]]=row[col]
    assert len(fields)==63
    counts={};candidates=[]
    for apostrophe in [False,True]:
        counts[str(apostrophe)]={}
        for name,text in fields.items():
            words=tokens(text,apostrophe);counts[str(apostrophe)][name]=len(words)
            if len(words)==83:
                output={n:[words[v] for v in row] for n,row in full.items()}
                candidates.append(dict(field=name,apostrophe=apostrophe,words=words,table_key_sha256=sha(canonical(words)),output=output))
    prior=P.parent/'word_units/result.json';old=json.loads(prior.read_text());assert old['field_word_counts']==counts
    result=dict(dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in [cp,source,prior,Path(__file__),P/'PLAN.md']},counts=counts,candidates=candidates,inventory_checks=126,mechanics=dict(supplied=supplied,codes=[0,1,7,82],decoded=['the','word1','the','word82']),interpretation='Fixed full-field83-slot word dictionary hypothesis only. No arbitrary lookup permutation, corpus truncation, language-model fit or word plaintext claimed.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(candidates=[dict(field=c['field'],apostrophe=c['apostrophe'],distinct_words=len(set(c['words'])),E1=c['output']['E1']) for c in candidates],inventory_checks=126)))
if __name__=='__main__':main()
