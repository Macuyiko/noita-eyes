import collections,hashlib,json,math,random,re,string,sys,time,unicodedata
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
DEP=ROOT/'experiments/homophonic_language';sys.path.insert(0,str(DEP));sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def model(lang):
    raw=(DEP/'resources'/f'{lang}.txt').read_bytes();text=raw.decode('utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    alphabet=string.ascii_lowercase+('äöå' if lang=='fi' else '')+string.digits+' '
    body=unicodedata.normalize('NFC',text[start.end():end.start()]).lower()
    body=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in body)).strip()
    lookup={c:i for i,c in enumerate(alphabet)};values=np.array([lookup[c] for c in body],dtype=np.int64)
    train=values[:7*len(values)//10];s=len(alphabet)
    c1=np.bincount(train,minlength=s).astype(float)
    c2=np.bincount(train[:-1]*s+train[1:],minlength=s**2).reshape(s,s)
    c3=np.bincount((train[:-2]*s+train[1:-1])*s+train[2:],minlength=s**3).reshape((s,)*3)
    c4=np.bincount(((train[:-3]*s+train[1:-2])*s+train[2:-1])*s+train[3:],minlength=s**4).reshape((s,)*4)
    p1=(c1+.5)/(len(train)+.5*s)
    p2=(c2+20*p1[None,:])/(c2.sum(axis=-1)[:,None]+20)
    p3=(c3+20*p2[None,:,:])/(c3.sum(axis=-1)[:,:,None]+20)
    p4=(c4+20*p3[None,:,:,:])/(c4.sum(axis=-1)[:,:,:,None]+20)
    scores=np.log(p4).ravel()
    return dict(alphabet=alphabet,size=s,values=values,quad_scores=scores,unigrams=p1,
                source_sha256=sha(raw),normalized_sha256=sha(body.encode()),
                model_sha256=sha(scores.astype('<f8').tobytes()+p1.astype('<f8').tobytes()))

def transform(rows,h):
    result={}
    for n,row in rows.items():
        deck=list(range(83));out=[]
        for card in row[h:]:
            rank=deck.index(card);out.append(rank);deck.pop(rank);deck.insert(41,card)
        result[n]=out
    return result

def split(rows,h):
    train=[];suffix=[]
    for row in rows.values():
        cut=2*(len(row)+h)//3-h
        train.append(np.array(row[:cut],dtype=np.int64));suffix.append(np.array(row[cut:],dtype=np.int64))
    return train,suffix

def fit(rows,h,m,seed):
    train,suffix=split(rows,h);grams,counts,affected,sizes=layout(train)
    mono=monogram_table(sum(map(len,train)),m['unigrams']);restarts=[];best=-math.inf;selected=None;started=time.monotonic()
    for r in range(8):
        if time.monotonic()-started>=600:return dict(status='UNKNOWN_TIMEOUT',restarts=restarts)
        score,key,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,m['unigrams'],250000,seed+r)
        scalar=score_segments([key[a] for a in train],m)['total'];assert abs(score-scalar)<1e-6
        restarts.append(dict(seed=seed+r,score=scalar,accepted=int(accepted)))
        if score>best:best=score;selected=key.copy()
    decoded={n:selected[np.array(row)].tolist() for n,row in rows.items()}
    key=selected.tolist()
    return dict(status='HEURISTIC_CANDIDATE',mapping=key,key_sha256=sha(dump(key)),restarts=restarts,
                train_score=score_segments([selected[a] for a in train],m),suffix_score=score_segments([selected[a] for a in suffix],m),
                decoded=decoded,text={n:''.join(m['alphabet'][v] for v in row) for n,row in decoded.items()},seconds=time.monotonic()-started)

def plant(rawrows,h,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=10000+3000*index;plain={};at=offset
    for n,row in rawrows.items():
        plain[n]=reserved[at:at+len(row)-h].tolist();at+=len(row)-h
        assert len(plain[n])==len(row)-h
    counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
    while sum(groups.values())<82:
        v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(seed);ranks=[i for i in range(83) if i!=41];rng.shuffle(ranks);mapping=[0]*83;pools={};at=0
    for ch in sorted(groups):
        pools[ch]=ranks[at:at+groups[ch]];at+=groups[ch]
        for rank in pools[ch]:mapping[rank]=ch
    raw={};selectors={}
    for n,text in plain.items():
        deck=list(range(83));out=[rng.randrange(83)] if h else [];sel=[]
        for ch in text:
            rank=rng.choice(pools[ch]);card=deck.pop(rank);deck.insert(41,card);out.append(card);sel.append(rank)
        raw[n]=out;selectors[n]=sel
    assert transform(raw,h)==selectors
    return dict(raw=raw,selectors=selectors,plaintext=plain,mapping=mapping,key_sha256=sha(dump(mapping)),input_sha256=sha(dump(plain)))

def accuracy(fit,plain,h):
    if fit['status']!='HEURISTIC_CANDIDATE':return 0.
    right=total=0
    for n,row in plain.items():
        cut=2*(len(row)+h)//3-h
        right+=sum(a==b for a,b in zip(fit['decoded'][n][cut:],row[cut:]));total+=len(row)-cut
    return right/total

def main():
    raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
    assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sum(map(len,rows.values()))==1036
    controlpath=ROOT/'experiments/omission_actual/inputs.json';controlinput=controlpath.read_bytes();ci=json.loads(controlinput)
    assert sha(controlinput)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
    actualcase=next(c for c in ci['cases'] if c['name']=='actual');ctrl=next(c for c in ci['cases'] if c['name']=='control')
    assert actualcase['full']==list(rows.values());control=dict(zip(rows,ctrl['full']))
    result=dict(corpus_sha256=sha(raw),control_input_sha256=sha(controlinput),coordinates='raw0based headerinclusive halfopen; raw floor(2n/3) split',
                versions=dict(numpy=np.__version__,numba=numba.__version__),
                dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in [P/'run.py',P/'PLAN.md',DEP/'run.py',DEP/'language.py']},combinations=[])
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for lang in ('en','fi'):
        m=model(lang)
        for h in (0,1):
            seed=282000+(10000 if lang=='fi' else 0)+h*1000
            info=dict(language=lang,h=h,alphabet=m['alphabet'],model={k:m[k] for k in ['source_sha256','normalized_sha256','model_sha256']},plants=[],admitted=False)
            result['combinations'].append(info);save()
            for i in range(2):
                p=plant(rows,h,m,i,seed+100+i);p['fit']=fit(p['selectors'],h,m,seed+200+i*10)
                p['suffix_accuracy']=accuracy(p['fit'],p['plaintext'],h);info['plants'].append(p);save()
                print(lang,h,'plant',i,'accuracy',p['suffix_accuracy'],flush=True)
            info['admitted']=all(p['suffix_accuracy']>=.9 for p in info['plants'])
            if info['admitted']:
                for name,data in [('actual',rows),('control',control)]:
                    derived=transform(data,h);info[name]=fit(derived,h,m,seed+400+(100 if name=='control' else 0));info[name]['derived_sha256']=sha(dump(derived));save()
                    print(lang,h,name,info[name].get('suffix_score'),flush=True)
            save()
    result['terminal']=True;save();print('FINISHED',flush=True)

if __name__=='__main__':main()
