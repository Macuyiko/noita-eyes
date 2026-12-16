import hashlib,json,math,random,re,struct,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def encode(s,pairs,index):
    out=[];i=0
    while i<len(s):
        token=s[i:i+2] if s[i:i+2] in pairs else s[i]
        out.append(index[token]);i+=len(token)
    return out
def main():
    resource=ROOT/'experiments/homophonic_language/resources/en.txt'
    receipt=json.loads((resource.parent/'receipt.json').read_text())
    assert sha(resource)==receipt['resources']['en']['sha256']
    text=resource.read_text(encoding='utf-8').split('*** START OF THE PROJECT GUTENBERG EBOOK',1)[1].split('***',1)[1].split('*** END OF THE PROJECT GUTENBERG EBOOK',1)[0]
    norm=re.sub('[^a-z]','',unicodedata.normalize('NFC',text).lower());train=norm[:len(norm)*7//10]
    counts=Counter(train[i:i+2] for i in range(len(train)-1))
    pairs=sorted(counts,key=lambda s:(-counts[s],s))[:57]
    inventory=list('abcdefghijklmnopqrstuvwxyz')+pairs;index={s:i for i,s in enumerate(inventory)}
    tokens=encode(train,set(pairs),index);hold=encode(norm[len(norm)*8//10:],set(pairs),index)
    assert len(inventory)==len(index)==83 and len(hold)>=2072
    one=Counter(tokens);two=Counter(zip(tokens,tokens[1:]));three=Counter(zip(tokens,tokens[1:],tokens[2:]))
    rows1=Counter(a for a,b in zip(tokens,tokens[1:]));rows2=Counter(zip(tokens,tokens[1:]))
    # Exact P3 context counts exclude the final unavailable following token.
    rows2=Counter((a,b) for a,b,d in zip(tokens,tokens[1:],tokens[2:]))
    p1=[(one[x]+.1)/(len(tokens)+8.3) for x in range(83)]
    p2={(b,d):(two[b,d]+5*p1[d])/(rows1[b]+5) for b in range(83) for d in range(83)}
    table=[math.log10((three[a,b,d]+5*p2[b,d])/(rows2[a,b]+5)) for a in range(83) for b in range(83) for d in range(83)]
    (P/'trigrams.bin').write_bytes(struct.pack('<'+'d'*len(table),*table))
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    actual=json.loads(cp.read_text())['full'];assert sum(map(len,actual.values()))==1036
    controlpath=ROOT/'experiments/isomorph_redundancy/controls.json'
    control=json.loads(controlpath.read_text())[0];assert control['seed']==234000 and control['status']=='ADMITTED'
    for n,a in actual.items():
        b=control['full'][n];assert Counter(a)==Counter(b) and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
    cases=[dict(name='actual',full=actual,seed=238101),dict(name='control',full=control['full'],seed=238201)]
    for j in range(2):
        key=list(range(83));random.Random(238001+j).shuffle(key);inverse={t:x for x,t in enumerate(key)}
        full={};truth={};at=j*1036
        for n,a in actual.items():
            truth[n]=hold[at:at+len(a)];full[n]=[inverse[t] for t in truth[n]];at+=len(a)
        cases.append(dict(name='plant'+str(j),full=full,truth=truth,true_key=key,seed=238301+j*100))
    reference=sorted(range(83),key=lambda x:(-one[x],x));(P/'jobs').mkdir(exist_ok=True)
    for case in cases:
        symbols=[]
        for a in case['full'].values():symbols.extend(a[:2*len(a)//3]);symbols.append(-1)
        (P/'jobs'/(case['name']+'.input.json')).write_text(json.dumps(dict(symbols=symbols,reference_order=reference,seed=case['seed'])))
    source=ROOT/'experiments/coordinate_pairs/Fit.cs';code=source.read_text()
    old='return table[((k[c[i]]*25+k[c[i+1]])*25+k[c[i+2]])*25+k[c[i+3]]];'
    assert old in code
    code=code.replace(old,'if(c[i]<0||c[i+1]<0||c[i+2]<0)return 0; return table[(k[c[i]]*83+k[c[i+1]])*83+k[c[i+2]]];')
    for a,b in [('c.Length-3','c.Length-2'),('j<4','j<3'),('counts[x]++','if(x>=0)counts[x]++'),
                ('200000','500000'),('199999','499999'),('>55','>120')]:code=code.replace(a,b)
    for a,b in [('625','6889'),('25','83'),('24','82')]:code=re.sub(r'\b'+a+r'\b',b,code)
    (P/'Fit.cs').write_text(code)
    # Direct delta fixtures at the score-definition level before any fit.
    rng=random.Random(238999)
    def score(xs,key):return sum(table[(key[a]*83+key[b])*83+key[d]] for a,b,d in zip(xs,xs[1:],xs[2:]) if min(a,b,d)>=0)
    for _ in range(64):
        xs=[rng.randrange(83) for _ in range(48)];xs[20]=-1;key=list(range(83));rng.shuffle(key);a,b=rng.sample(range(83),2)
        affected=[i for i in range(len(xs)-2) if a in xs[i:i+3] or b in xs[i:i+3]]
        oldscore=score(xs,key);local=lambda:sum(0 if min(xs[i:i+3])<0 else table[(key[xs[i]]*83+key[xs[i+1]])*83+key[xs[i+2]]] for i in affected)
        before=local();key[a],key[b]=key[b],key[a]
        assert abs((score(xs,key)-oldscore)-(local()-before))<1e-8
    out=dict(corpus_sha256=sha(cp),resource_sha256=sha(resource),normalized_sha256=hashlib.sha256(norm.encode()).hexdigest(),
             control_sha256=sha(controlpath),adapted_source_sha256=sha(source),table_sha256=sha(P/'trigrams.bin'),
             prepare_sha256=sha(Path(__file__)),inventory=inventory,source_train_letters=len(train),source_train_tokens=len(tokens),
             cases=cases,delta_fixtures=64)
    (P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(inventory=inventory,train_tokens=len(tokens),cases=[x['name'] for x in cases])))
if __name__=='__main__':main()
