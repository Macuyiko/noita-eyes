import hashlib,itertools,json,random,time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
P,D,S,K=83,33,8,41
PAIRS=np.array(list(itertools.combinations(range(P),2)),dtype=np.int64)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def score(keys,rows):
    keys=np.asarray(keys,dtype=np.int64);batch=len(keys);ix=np.arange(batch)
    bad=np.zeros(batch,dtype=np.int64)
    for row in rows.values():
        deck=keys.copy();pos=np.argsort(deck,axis=1)
        for t,c in enumerate(row):
            a=pos[:,c].copy();bad+=((a+t*S)%P>=K)
            b=(a+D)%P;y=deck[ix,b].copy()
            deck[ix,a]=y;deck[ix,b]=c;pos[:,c]=b;pos[ix,y]=a
    return bad.tolist()

def literal(key,rows):
    words={}
    for n,row in rows.items():
        deck=list(key);word=[]
        for c in row:
            i=deck.index(c);word.append(i);j=(i+D)%P
            deck[i],deck[j]=deck[j],deck[i];deck=deck[-S:]+deck[:-S]
        words[n]=word
    return words

def neighbours(key):
    out=np.tile(key,(len(PAIRS),1));ix=np.arange(len(PAIRS));a,b=PAIRS.T
    out[ix,a]=np.asarray(key)[b];out[ix,b]=np.asarray(key)[a]
    return out

def descend(key,train):
    key=list(key);value=score([key],train)[0];path=[dict(key=key,score=value)]
    stop='step_limit'
    for step in range(8):
        if value==0:stop='zero';break
        options=neighbours(key);values=score(options,train);best=min(range(len(values)),key=values.__getitem__)
        if values[best]>=value:stop='local_minimum';break
        key=options[best].tolist();value=values[best]
        path.append(dict(key=key,score=value,swap=PAIRS[best].tolist()))
    if value==0:stop='zero'
    return dict(path=path,stop=stop,key_sha256=digest(key))

def main():
    started=time.monotonic();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    source_path=ROOT/'experiments/naugam_linked_circle/sources.json';sources=json.loads(source_path.read_bytes())
    result=dict(corpus_sha256=sha(corpus),source_file_sha256=sha(source_path),code_sha256=sha(Path(__file__)),
                parameter=[P,D,S,K],coordinates='raw zero-based/header-inclusive/half-open; raw0 external',sources=[])
    for index,src in enumerate(sources):
        rng=random.Random(806000+index);key=src['key'];rows=src['payload'];cuts=src['cuts']
        train={n:r[:cuts[n]]for n,r in rows.items()}
        assert sum(map(len,train.values()))==817 and score([key],train)==[0]
        assert literal(key,rows)==src['inputs']
        one=score(neighbours(key),train);random_keys=[rng.sample(range(P),P)for _ in range(128)]
        random_scores=score(random_keys,train)
        checks=[]
        # independent literal scoring for every single-swap neighbour and random key
        for k,expected in zip(list(neighbours(key))+random_keys,one+random_scores):
            words=literal(list(map(int,k)),train);actual=sum(h>=K for w in words.values()for h in w)
            assert actual==expected
        records=[]
        for distance in [1,2,4,8,16,'random']:
            for rep in range(2):
                if distance=='random':start=rng.sample(range(P),P);swaps=[]
                else:
                    slots=rng.sample(range(P),2*distance);start=list(key);swaps=list(zip(slots[::2],slots[1::2]))
                    for a,b in swaps:start[a],start[b]=start[b],start[a]
                rec=descend(start,train);frozen=rec['path'][-1]['key'];words=literal(frozen,rows)
                rec.update(start_distance=distance,rep=rep,start_swaps=swaps,
                    reserve_illegal=sum(h>=K for n,w in words.items()for h in w[cuts[n]:]),
                    plaintext_head_mismatches=sum(a!=b for n,w in words.items()for a,b in zip(w,src['inputs'][n])),
                    exact_source_key=frozen==key)
                for item in rec['path']:
                    actual=sum(h>=K for w in literal(item['key'],train).values()for h in w)
                    assert actual==item['score']
                records.append(rec)
                print(index,distance,rep,[r['score']for r in rec['path']],rec['stop'],
                      'reserve',rec['reserve_illegal'],'exact',rec['exact_source_key'],flush=True)
        result['sources'].append(dict(seed=src['seed'],key_sha256=digest(key),train_sha256=digest(train),
            one_swap_scores=one,random_scores=random_scores,random_keys_sha256=digest(random_keys),records=records))
        result['seconds']=time.monotonic()-started
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
