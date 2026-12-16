import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def transform(rows,h):
    result={}
    for name,row in rows.items():
        deck=list(range(83));out=[]
        for rank in row[h:]:out.append(deck[rank]);deck[0],deck[rank]=deck[rank],deck[0]
        result[name]=out
    return result

def positional(ranks,initial):
    deck=list(initial);out=[]
    for rank in ranks:out.append(deck[rank]);deck[0],deck[rank]=deck[rank],deck[0]
    return out

def card_to_position(cards,n):
    deck=list(range(n));out=[]
    for card in cards:
        rank=deck.index(card);out.append(rank);deck[0],deck[rank]=deck[rank],deck[0]
    return out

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
    freq=collections.Counter(c for row in plain.values() for c in row);groups={c:1 for c in freq}
    while sum(groups.values())<83:
        c=max(groups,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(seed);labels=rng.sample(range(83),83);G=[0]*83;pools={};at=0
    for c in sorted(groups):
        pools[c]=labels[at:at+groups[c]];at+=groups[c]
        for label in pools[c]:G[label]=c
    C=rng.sample(range(83),83);H=[G[c] for c in C];raw={}
    for name,text in plain.items():
        deck=C[:];out=[rng.randrange(83)] if h else []
        for c in text:
            label=rng.choice(pools[c]);rank=deck.index(label);out.append(rank);deck[0],deck[rank]=deck[rank],deck[0]
        raw[name]=out
    derived=transform(raw,h);assert {n:[H[c] for c in row] for n,row in derived.items()}==plain
    key=dict(C=C,G=G,H=H)
    return dict(seed=seed,offset_in_final20percent=offset,key=key,key_sha256=sha(canonical(key)),raw=raw,plaintext=plain)

def accuracy(answer,source,h):
    correct=0
    for name,text in source['plaintext'].items():
        cut=2*len(source['raw'][name])//3-h;correct+=sum(a==b for a,b in zip(answer['decoded'][name][cut:],text[cut:]))
    return dict(correct=correct,total=348,passed=correct>=math.ceil(.9*348))

def main():
    path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape=corpus['full'];assert sum(map(len,shape.values()))==1036
    mechanics=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for length in range(4):
                for word in itertools.product(range(n),repeat=length):
                    latent=positional(word,range(n));physical=positional(word,C);assert physical==[C[v] for v in latent]
                    assert card_to_position(latent,n)==list(word)
                    for i in range(1,length):assert (word[i]==0)==(latent[i]==latent[i-1])
                    mechanics+=1
    assert mechanics==21030 and positional([1,2,1],range(3))==[1,2,0] and card_to_position([1,2,1],3)==[1,2,2]
    models={lang:model(lang) for lang in ('en','fi')};sources=[]
    # Preflight every source length before the first language fit.
    for mi,(lang,m) in enumerate(models.items()):
        for h in (0,1):
            for index in (0,1):sources.append(dict(language=lang,h=h,index=index,source=plant(shape,h,m,index,363001+mi*10000+h*100+index)))
    rho=list(range(83));tail=list(range(1,83));random.Random(363201).shuffle(tail);rho[1:]=tail;pi=[82 if c==0 else 0 if c==82 else c for c in rho];assert pi[0]==82 and sorted(pi)==list(range(83))
    control={n:[pi[c] for c in row] for n,row in shape.items()};result=dict(corpus_sha256=sha(path.read_bytes()),mechanics_cases=mechanics,control_permutation=pi,models={lang:{k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')} for lang,m in models.items()},calibration=[],actual=[])
    for mi,(lang,m) in enumerate(models.items()):
        for h in (0,1):
            gate=True
            for item in [s for s in sources if s['language']==lang and s['h']==h]:
                index=item['index'];source=item['source'];name=f'{lang}_h{h}_plant{index}';answer=fit(name,source['raw'],h,m,363100+mi*10000+h*100+index*10)
                acc=accuracy(answer,source,h) if answer['status']=='HEURISTIC_CANDIDATE' else dict(passed=False);result['calibration'].append(dict(**item,fit=answer,accuracy=acc));gate&=acc['passed'];print(name,acc,flush=True)
            if gate:
                for label,raw in [('actual',shape),('control',control)]:
                    name=f'{lang}_h{h}_{label}';answer=fit(name,raw,h,m,363500+mi*10000+h*100+(label=='control')*10);result['actual'].append(dict(language=lang,h=h,input=label,fit=answer));print(name,answer['status'],flush=True)
            else:print(lang,h,'ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    result['hashes']={str(p.relative_to(R)).replace('\\','/'):sha(p.read_bytes()) for p in [P/'PLAN.md',P/'run.py',R/'experiments/numeric_middle_deck/run.py',R/'experiments/homophonic_language/run.py',R/'experiments/homophonic_language/language.py']}
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
