import hashlib,itertools,json,random
from functools import lru_cache
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def bounds(a,b):
    n,m=len(a),len(b); lengths=[[0]*m for _ in a]; conflicts=[[None]*m for _ in a]
    for i in range(n):
        for j in range(m):
            forward={}; back={}
            for k in range(min(n-i,m-j)):
                x,y=a[i+k],b[j+k]
                if (x in forward and forward[x]!=y) or (y in back and back[y]!=x):
                    conflicts[i][j]=[i+k,j+k]; break
                forward[x]=y;back[y]=x; lengths[i][j]+=1
    distance=[[n+m]*m for _ in a]; choice={}; edge_count=0
    for i in range(n-1,-1,-1):
        for j in range(m-1,-1,-1):
            if n-i==m-j and n-i<=lengths[i][j]:
                distance[i][j]=0;choice[i,j]=['finish',n-i-1];continue
            for k in range(lengths[i][j]):
                x,y=i+k,j+k
                for kind,ni,nj in [('substitute',x+1,y+1),('delete_E1',x+1,y),('insert_W1',x,y+1)]:
                    if ni>=n or nj>=m:continue
                    edge_count+=1
                    value=1+distance[ni][nj]
                    if value<distance[i][j]:distance[i][j]=value;choice[i,j]=[kind,k]
    i=j=0; path=[]
    while True:
        kind,k=choice[i,j]; step=dict(entry=[i,j],matched_operations=k,edit=kind);path.append(step)
        if kind=='finish':break
        i+=k+(kind!='insert_W1');j+=k+(kind!='delete_E1')
    return dict(minimum=distance[0][0],lengths=lengths,conflicts=conflicts,distance=distance,path=path,evaluated_edges=edge_count)

def oracle(a,b):
    @lru_cache(None)
    def f(i,j,items):
        if i==len(a)-1 and j==len(b)-1:return 0
        answer=len(a)+len(b); mapping=dict(items)
        if i+1<len(a) and j+1<len(b):
            x,y=a[i+1],b[j+1]
            if (x not in mapping or mapping[x]==y) and (y not in mapping.values() or mapping.get(x)==y):
                new=dict(mapping);new[x]=y
                answer=f(i+1,j+1,tuple(sorted(new.items())))
        for di,dj in ((1,1),(1,0),(0,1)):
            ni,nj=i+di,j+dj
            if ni<len(a) and nj<len(b):answer=min(answer,1+f(ni,nj,((a[ni],b[nj]),)))
        return answer
    return f(0,0,((a[0],b[0]),))

def encode(word,deck,key):
    out=[deck[0]]
    for c in word:deck=[deck[i] for i in key[c]];out.append(deck[0])
    return out

def plant(rows,seed):
    rng=random.Random(seed);heads=rng.sample(range(1,83),37);key=[]
    for head in heads:
        rest=[i for i in range(83) if i!=head];rng.shuffle(rest);key.append([head]+rest)
    base=[rng.randrange(37) for _ in range(98)]; cuts=sorted(rng.sample(range(2,98),4)); changed=[]
    for i,c in enumerate(base):
        if i in cuts:changed.append(rng.randrange(37))
        changed.append(c)
    words={};decks={};raw={}
    for name,row in rows.items():
        word=base if name=='E1' else changed if name=='W1' else [rng.randrange(37) for _ in range(len(row)-1)]
        deck=list(range(83));rng.shuffle(deck);words[name]=word;decks[name]=deck;raw[name]=encode(word,deck,key)
        assert len(raw[name])==len(row) and all(a!=b for a,b in zip(raw[name],raw[name][1:]))
    fixture=dict(seed=seed,key=key,words=words,decks=decks,raw=raw,insertion_before_base_operation=cuts)
    fixture['key_sha256']=sha(canonical(key));fixture['input_sha256']=sha(canonical(dict(words=words,decks=decks)))
    fixture['analyses']={str(h):bounds(raw['E1'][h:],raw['W1'][h:]) for h in (0,1)}
    assert all(c['minimum']==4 for c in fixture['analyses'].values())
    return fixture

def main():
    cp=R/'data/corpus.json';corpus=json.loads(cp.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    tiny=[s for n in range(1,5) for s in itertools.product(range(2),repeat=n)]
    tiny_count=0
    for a,b in itertools.product(tiny,repeat=2):assert bounds(a,b)['minimum']==oracle(a,b);tiny_count+=1
    fixtures=[plant(rows,353001+i) for i in range(6)]
    ctrlpath=R/'experiments/omission_actual/inputs.json';ci=json.loads(ctrlpath.read_bytes());ctrl=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    result=dict(corpus_sha256=sha(cp.read_bytes()),control_sha256=sha(ctrlpath.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),tiny_cases=tiny_count,fixtures=fixtures,cases=[])
    for label,data in [('actual',rows),('control',ctrl)]:
        for h in (0,1):
            analysis=bounds(data['E1'][h:],data['W1'][h:]);result['cases'].append(dict(input=label,raw_entry=h,analysis=analysis))
            print(label,h,analysis['minimum'],analysis['path'],flush=True)
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
