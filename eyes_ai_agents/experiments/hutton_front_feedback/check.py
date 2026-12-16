"""Position-map inverse and independent Counter quadgram scoring."""
import collections,hashlib,itertools,json,math,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
corpusbytes=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(corpusbytes)['full'];assert sha(corpusbytes)==r['corpus_sha256']
for path,digest in r['dependencies'].items():assert sha((ROOT/path).read_bytes())==digest
ctrlbytes=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(ctrlbytes)==r['control_sha256']
ctrl=next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control');actual=list(corpus.values())
for row,other in zip(actual,ctrl):
    cut=2*len(row)//3;assert len(row)==len(other)
    for a,b in ((0,cut),(cut,len(row))):
        assert collections.Counter(row[a:b])==collections.Counter(other[a:b])
        assert collections.Counter(zip(row[a:b-1],row[a+1:b]))==collections.Counter(zip(other[a:b-1],other[a+1:b]))
        assert row[a:a+4]==other[a:a+4] and row[b-4:b]==other[b-4:b]
def repeated(data):
    c=collections.Counter(tuple(row[i:i+4]) for row in data for i in range(len(row)-3))
    return {g:n for g,n in c.items() if n>1}
assert repeated(actual)==repeated(ctrl)
models={}
for lang,receipt in r['models'].items():
    source=(ROOT/receipt['path']).read_bytes();assert sha(source)==receipt['raw_sha256']
    lines=source.decode('utf-8-sig').splitlines();a=next(i for i,l in enumerate(lines) if l.startswith('*** START OF '));b=next(i for i,l in enumerate(lines) if l.startswith('*** END OF '))
    text=unicodedata.normalize('NFC','\n'.join(lines[a+1:b])).upper().translate(str.maketrans('ÄÖÅ','AOA'))
    text=''.join(c for c in ' '.join(text.split()) if 32<=ord(c)<=126)
    assert sha(text.encode())==receipt['normalized_sha256'];train=text[:7*len(text)//10]
    assert sha(train.encode())==receipt['train_sha256'] and len(train)==receipt['train_chars']
    counts=collections.Counter(train[i:i+4] for i in range(len(train)-3));models[lang]=(counts,len(train)-3+.1*95**4)

def decode(row,h,K,prefix=False):
    positions=dict(enumerate(range(83)));out=[]
    for c in row[h:2*len(row)//3 if prefix else len(row)]:
        front=next(v for v,pos in positions.items() if pos==0)
        ci=positions[c];pi=(ci-K-front-1)%83;p=next(v for v,pos in positions.items() if pos==pi)
        out.append(p);positions[p]=ci;positions[c]=pi
    return out

def score(texts,mode,lang):
    counts,den=models[lang];observed=collections.Counter()
    for text in texts:
        if mode=='base83':text=text.replace('_',' ')
        text=text.upper();observed.update(text[i:i+4] for i in range(len(text)-3))
    return math.fsum(n*math.log10((counts.get(g,0)+.1)/den) for g,n in observed.items())

datasets=[(p['name'],p['rows'],p['result']) for p in r['plants']]+[('actual',actual,r['actual']),('control',ctrl,r['control'])]
for name,rows,result in datasets:
    assert len(result['candidates'])==166
    assert [(a['h'],a['K']) for a in result['candidates']]==list(itertools.product((0,1),range(1,84)))
    for candidate in result['candidates']:
        codes=[decode(row,candidate['h'],candidate['K'],True) for row in rows]
        assert len(candidate['scores'])==4
        for mode,alphabet in r['alphabets'].items():
            texts=[''.join(alphabet[v] for v in code) for code in codes]
            for lang in models:assert abs(score(texts,mode,lang)-candidate['scores'][mode+'/'+lang])<1e-7
    frozenbytes=(P/'freezes'/f'{name}.json').read_bytes();assert sha(frozenbytes)==result['freeze_sha256'];frozen=json.loads(frozenbytes)
    for profile,out in result['outputs'].items():
        key=out['parameters'];assert frozen[profile]==key;h=key['h'];mode=key['mode'];lang=key['language']
        field=mode+'/'+lang;choices=[c for c in result['candidates'] if c['h']==h];best=max(c['scores'][field] for c in choices)
        selected=min((c for c in choices if c['scores'][field]>=best-1e-9),key=lambda c:c['K'])
        assert selected['K']==key['K'] and selected['scores'][field]==key['train_score']
        codes=[decode(row,h,key['K']) for row in rows];alphabet=r['alphabets'][mode]
        texts=[''.join(alphabet[v] for v in code) for code in codes];assert texts==out['texts']
        prefix=[text[:2*len(row)//3-h] for text,row in zip(texts,rows)];reserve=[text[2*len(row)//3-h:] for text,row in zip(texts,rows)]
        assert sum(map(len,reserve))==348
        assert abs(score(prefix,mode,lang)-key['train_score'])<1e-7
        assert abs(score(reserve,mode,lang)-out['reserve_score'])<1e-7
        assert sha(dump(dict(initial=list(range(83)),**key)))==out['key_sha256']
for p in r['plants']:
    out=p['result']['outputs'][f"{p['h']}/{p['mode']}/en"]
    assert out['parameters']['K']==p['K'] and out['texts']==p['plaintext']
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             input_sha256={name:sha(dump(rows)) for name,rows,_ in datasets},
             plant_plaintext_sha256={p['name']:sha(dump(p['plaintext'])) for p in r['plants']},
             plant_key_sha256={p['name']:sha(dump(dict(initial=list(range(83)),K=p['K'],h=p['h'],mode=p['mode']))) for p in r['plants']},
             verified='All3984prefix scores via independent position decoding/Counter models; all48frozen profiles/fulltexts/reserve scores; four true-key plants exact; control invariants and hashes. Finite literal family only.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
