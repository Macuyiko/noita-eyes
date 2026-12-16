import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def decode(row,h,n=83):
    previous=row[0] if h else 0;out=[]
    for c in row[h:]:
        previous=(c-previous)%n;out.append(previous)
    return out

def encode(codes,primer=None,n=83):
    previous=0 if primer is None else primer;out=[] if primer is None else [primer]
    for z in codes:out.append((z+previous)%n);previous=z
    return out

def transform(rows,h):return {name:decode(row,h) for name,row in rows.items()}

def split(rows,h):
    train=[];suffix=[]
    for row in rows.values():
        cut=2*(len(row)+h)//3-h;train.append(np.array(row[:cut],np.int64));suffix.append(np.array(row[cut:],np.int64))
    return train,suffix

def fit(name,raw,h,m,seed):
    rows=transform(raw,h);train,suffix=split(rows,h);grams,counts,affected,sizes=layout(train);mono=monogram_table(sum(map(len,train)),m['unigrams']);start=time.monotonic();records=[];best=-math.inf;selected=None
    for r in range(8):
        if time.monotonic()-start>=600:return dict(name=name,status='UNKNOWN_SAFETY',restarts=records)
        score,key,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,m['unigrams'],250000,seed+r)
        scalar=score_segments([key[a] for a in train],m)['total'];assert abs(score-scalar)<1e-6
        records.append(dict(seed=seed+r,score=scalar,key=key.tolist(),accepted=int(accepted)))
        if score>best:best=score;selected=key.copy()
    frozen=dict(mapping=selected.tolist(),training_score=best);data=canonical(frozen)+b'\n';(P/(name+'.frozen.json')).write_bytes(data)
    decoded={n:selected[np.array(row,np.int64)].tolist() for n,row in rows.items()};text={n:''.join(m['alphabet'][c] for c in row) for n,row in decoded.items()}
    return dict(name=name,status='HEURISTIC_CANDIDATE',h=h,restarts=records,frozen=frozen,frozen_sha256=sha(data),decoded=decoded,text=text,training_score=score_segments([selected[a] for a in train],m),suffix_score=score_segments([selected[a] for a in suffix],m),seconds=time.monotonic()-start)

def plant(shape,h,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=21000+3000*index;at=offset;plain={}
    for name,row in shape.items():plain[name]=reserved[at:at+len(row)-h].tolist();at+=len(row)-h;assert len(plain[name])==len(row)-h
    freq=collections.Counter(c for row in plain.values() for c in row);groups={c:2 for c in freq};assert sum(groups.values())<=83
    while sum(groups.values())<83:
        c=max(groups,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(seed);labels=rng.sample(range(83),83);F=[0]*83;pools={};at=0
    for c in sorted(groups):
        pools[c]=labels[at:at+groups[c]];at+=groups[c]
        for label in pools[c]:F[label]=c
    raw={}
    for name,text in plain.items():
        previous=rng.randrange(83) if h else 0;out=[previous] if h else []
        for c in text:
            allowed=[z for z in pools[c] if not out or (z+previous)%83!=out[-1]];assert allowed
            z=rng.choice(allowed);out.append((z+previous)%83);previous=z
        raw[name]=out;assert all(a!=b for a,b in zip(out,out[1:]))
    derived=transform(raw,h);assert {n:[F[c] for c in row] for n,row in derived.items()}==plain
    return dict(seed=seed,offset_in_final20percent=offset,key=F,key_sha256=sha(canonical(F)),raw=raw,plaintext=plain)

def accuracy(answer,source,h):
    correct=0
    for name,text in source['plaintext'].items():
        cut=2*len(source['raw'][name])//3-h;correct+=sum(a==b for a,b in zip(answer['decoded'][name][cut:],text[cut:]))
    return dict(correct=correct,total=348,passed=correct>=math.ceil(.9*348))

def mechanics():
    count=0
    for n in (2,3,5,7):
        for length in range(5):
            for codes in itertools.product(range(n),repeat=length):
                for primer in [None,*range(n)]:
                    raw=encode(codes,primer,n);h=int(primer is not None);assert decode(raw,h,n)==list(codes)
                    independent=[(sum((-1)**(i-j)*raw[h+j] for j in range(i+1))+(-1)**(i+1)*(primer or 0))%n for i in range(length)]
                    assert independent==list(codes);count+=1
    assert decode([1,2,1],0)==[1,1,0] and [(c-([0,1,2][i]))%83 for i,c in enumerate([1,2,1])]==[1,1,82]
    return count

def main():
    path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    count=mechanics();models={lang:model(lang) for lang in ('en','fi')};sources=[]
    for mi,(lang,m) in enumerate(models.items()):
        for h in (0,1):
            for index in (0,1):sources.append(dict(language=lang,h=h,index=index,source=plant(shape,h,m,index,364001+mi*10000+h*100+index)))
    pi=list(range(83));tail=list(range(1,83));random.Random(364201).shuffle(tail);pi[1:]=tail
    assert sorted(pi)==list(range(83)) and pi[0]==0 and not any(all(pi[x]==a*x%83 for x in range(83)) for a in range(1,83))
    control={n:[pi[c] for c in row] for n,row in shape.items()}
    for h in (0,1):
        before=transform(shape,h);after=transform(control,h);pairs=collections.defaultdict(set)
        for n in shape:
            for a,b in zip(before[n],after[n]):pairs[a].add(b)
        assert any(len(v)>1 for v in pairs.values())
    result=dict(corpus_sha256=sha(path.read_bytes()),mechanics_cases=count,control_permutation=pi,models={lang:{k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')} for lang,m in models.items()},calibration=[],actual=[])
    for mi,(lang,m) in enumerate(models.items()):
        for h in (0,1):
            gate=True
            for item in [s for s in sources if s['language']==lang and s['h']==h]:
                index=item['index'];source=item['source'];name=f'{lang}_h{h}_plant{index}';answer=fit(name,source['raw'],h,m,364100+mi*10000+h*100+index*10)
                acc=accuracy(answer,source,h) if answer['status']=='HEURISTIC_CANDIDATE' else dict(passed=False);result['calibration'].append(dict(**item,fit=answer,accuracy=acc));gate&=acc['passed'];print(name,acc,flush=True)
            if gate:
                for label,raw in [('actual',shape),('control',control)]:
                    name=f'{lang}_h{h}_{label}';answer=fit(name,raw,h,m,364500+mi*10000+h*100+(label=='control')*10);result['actual'].append(dict(language=lang,h=h,input=label,fit=answer));print(name,answer['status'],flush=True)
            else:print(lang,h,'ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    result['hashes']={str(p.relative_to(R)).replace('\\','/'):sha(p.read_bytes()) for p in [P/'PLAN.md',P/'run.py',R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/run.py',R/'experiments/homophonic_language/language.py']}
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
