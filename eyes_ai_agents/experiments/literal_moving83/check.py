import collections,hashlib,json,math,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());deps=[R/'data/corpus.json',P.parent/'omission_actual/inputs.json',P/'source/base83.ts',P/'run.py',P/'PLAN.md',P/'source/receipt.json']
for field,p in zip(['corpus_sha256','control_sha256','source_sha256','code_sha256','plan_sha256'],deps):assert r[field]==sha(p)
assert r['alphabets']['ascii32']==''.join(map(chr,range(32,115)))
source=deps[2].read_text();literal=re.search(r'digitCharacters\s*=\s*\[(.*?)^\];',source,re.S|re.M).group(1);assert ''.join(re.findall('"(.)"',literal))==r['alphabets']['base83']
sr=json.loads(deps[5].read_text());assert sr['sha256']==sha(deps[2]) and sr['http']==200
models={}
for lang,receipt in r['models'].items():
    path=R/receipt['path'];deps.append(path);assert sha(path)==receipt['raw_sha256'];text=path.read_text(encoding='utf-8-sig')
    start=re.search(r'^\*\*\* START OF [^\r\n]*',text,re.M);end=re.search(r'^\*\*\* END OF [^\r\n]*',text,re.M);assert start and end
    text=unicodedata.normalize('NFC',text[start.end():end.start()]).upper().replace('Ä','A').replace('Ö','O').replace('Å','A');text=re.sub(r'\s+',' ',text).strip();text=''.join(x for x in text if 32<=ord(x)<=126)
    train=text[:len(text)*7//10];assert hashlib.sha256(text.encode()).hexdigest()==receipt['normalized_sha256'] and hashlib.sha256(train.encode()).hexdigest()==receipt['train_sha256'] and len(train)==receipt['train_chars']
    models[lang]=(collections.Counter(train[i:i+4] for i in range(len(train)-3)),len(train)-3+.1*95**4)
def score(texts,mode,lang):
    counts,den=models[lang];grams=collections.Counter()
    for text in texts:
        if mode=='base83':text=text.replace('_',' ')
        text=text.upper();grams.update(text[i:i+4] for i in range(len(text)-3))
    return math.fsum(n*math.log10((counts.get(g,0)+.1)/den) for g,n in grams.items())
def decode(row,h,K,prefix):
    at={i:i for i in range(83)};where={i:i for i in range(83)};out=[]
    for c in row[h:(2*len(row)//3 if prefix else len(row))]:
        ci=where[c];pi=(ci-K)%83;p=at[pi];out.append(p);at[ci]=p;at[pi]=c;where[p]=ci;where[c]=pi
    return out
def inspect(name,rows,saved):
    expected={}
    assert len(saved['candidates'])==164
    for row in saved['candidates']:
        h,K=row['h'],row['K'];assert h in [0,1] and 1<=K<=82 and (h,K) not in expected
        codes=[decode(raw,h,K,True) for raw in rows];scores={}
        for mode,alphabet in r['alphabets'].items():
            texts=[''.join(alphabet[v] for v in code) for code in codes]
            for lang in models:
                key=mode+'/'+lang;scores[key]=score(texts,mode,lang);assert abs(scores[key]-row['scores'][key])<1e-8
        expected[h,K]=scores
    assert len(expected)==164
    fp=P/'freezes'/(name+'.json');deps.append(fp);assert sha(fp)==saved['freeze_sha256'];freeze=json.loads(fp.read_text());assert freeze['dataset']==name and freeze['code_sha256']==r['code_sha256']
    assert set(saved['outputs'])==set(freeze['parameters']) and len(saved['outputs'])==8
    for profile,output in saved['outputs'].items():
        h,mode,lang=profile.split('/');h=int(h);key=output['parameters'];scores={K:expected[h,K][mode+'/'+lang] for K in range(1,83)};best=max(scores.values());K=min(K for K,s in scores.items() if s>=best-1e-9)
        assert key==freeze['parameters'][profile] and key['h']==h and key['K']==K and key['mode']==mode and key['language']==lang and abs(key['train_score']-scores[K])<1e-8
        codes=[decode(raw,h,K,False) for raw in rows];texts=[''.join(r['alphabets'][mode][v] for v in code) for code in codes];assert texts==output['texts']
        prefix=[text[:2*len(raw)//3-h] for raw,text in zip(rows,texts)];suffix=[text[2*len(raw)//3-h:] for raw,text in zip(rows,texts)]
        assert sum(map(len,suffix))==348 and abs(score(prefix,mode,lang)-key['train_score'])<1e-8 and abs(score(suffix,mode,lang)-output['reserve_score'])<1e-8
        assert output['prefix_input_alphabet']==len({v for raw,code in zip(rows,codes) for v in code[:2*len(raw)//3-h]})
        assert output['key_sha256']==hashlib.sha256(json.dumps(dict(initial=list(range(83)),**key),sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(prefix_scores=656,selected_profiles=8)
c=json.loads(deps[0].read_text())['full'];assert sum(map(len,c.values()))==1036;lengths=list(map(len,c.values()))
phrase='THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. CASE 0123456789: 42? CHECK EVERY SYMBOL. '
for plant in r['plants']:
    mode=plant['mode'];h=plant['h'];K=plant['K'];alphabet=r['alphabets'][mode];assert K==(17 if h==0 else 59)
    assert list(map(len,plant['rows']))==lengths
    for i,(raw,plain) in enumerate(zip(plant['rows'],plant['plaintext'])):
        expected=''.join(phrase[(7*i+j)%len(phrase)] for j in range(lengths[i]-h));expected=expected.replace(' ','_') if mode=='base83' else expected;assert plain==expected
        assert ''.join(alphabet[v] for v in decode(raw,h,K,False))==plain
    inspect(plant['name'],plant['rows'],plant['result']);selected=plant['result']['outputs'][f'{h}/{mode}/en'];assert selected['parameters']['K']==K and selected['texts']==plant['plaintext']
actual=inspect('actual',list(c.values()),r['actual']);control=inspect('control',json.loads(deps[1].read_text())['control']['rows'],r['control'])
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in deps},actual=actual,control=control,plants=4,exact_reserved_characters=4*348,total_prefix_scores=6*656)
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
