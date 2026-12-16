import hashlib,itertools,json,random
from functools import lru_cache
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def bounds(a,b):
    n,m=len(a),len(b);L=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n):
        for j in range(m):
            forward={};reverse={}
            for k in range(min(n-i,m-j)):
                x,y=a[i+k],b[j+k]
                if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):break
                forward[x]=y;reverse[y]=x;L[i][j]+=1
    distance=[[n+m+1]*(m+1) for _ in range(n+1)];choices={}
    for i in range(n,-1,-1):
        for j in range(m,-1,-1):
            if n-i==m-j and n-i<=L[i][j]:distance[i][j]=0;choices[i,j]=['finish',n-i];continue
            for k in range(L[i][j]+1):
                x,y=i+k,j+k
                for name,di,dj in [('substitute',1,1),('delete_E1',1,0),('insert_W1',0,1)]:
                    ni,nj=x+di,y+dj
                    if ni>n or nj>m:continue
                    value=1+distance[ni][nj]
                    if value<distance[i][j]:distance[i][j]=value;choices[i,j]=[name,k]
    path=[];i=j=0
    while True:
        kind,k=choices[i,j];path.append(dict(consumed=[i,j],matched_outputs=k,edit=kind))
        if kind=='finish':break
        i+=k+(kind!='insert_W1');j+=k+(kind!='delete_E1')
    return dict(minimum=distance[0][0],lengths=L,distance=distance,path=path)

def oracle(a,b):
    @lru_cache(None)
    def visit(i,j,items):
        if i==len(a) and j==len(b):return 0
        result=len(a)+len(b);mapping=dict(items)
        if i<len(a) and j<len(b):
            x,y=a[i],b[j]
            if (x not in mapping or mapping[x]==y) and (y not in mapping.values() or mapping.get(x)==y):
                new=dict(mapping);new[x]=y;result=visit(i+1,j+1,tuple(sorted(new.items())))
        for di,dj in ((1,1),(1,0),(0,1)):
            if i+di<=len(a) and j+dj<=len(b):result=min(result,1+visit(i+di,j+dj,()))
        return result
    return visit(0,0,())

def encode(word,deck,heads,categories,perms):
    out=[]
    for c in word:out.append(deck[heads[c]]);deck=[deck[p] for p in perms[categories[c]]]
    return out

def plant(rows,seed):
    rng=random.Random(seed);heads=rng.sample(range(83),37);categories=[rng.randrange(2) for _ in range(37)]
    perms=[list(range(1,83))+[0],[1,0]+list(range(2,83))];base=[rng.randrange(37) for _ in range(99)];cuts=sorted(rng.sample(range(2,99),4));changed=[]
    for i,c in enumerate(base):
        if i in cuts:changed.append(rng.randrange(37))
        changed.append(c)
    decks={};words={};raw={}
    for name,row in rows.items():
        word=base if name=='E1' else changed if name=='W1' else [rng.randrange(37) for _ in row]
        deck=list(range(83));rng.shuffle(deck);decks[name]=deck;words[name]=word;raw[name]=encode(word,deck,heads,categories,perms)
        assert len(raw[name])==len(row)
    key=dict(heads=heads,categories=categories,perms=perms)
    analyses={str(h):bounds(raw['E1'][h:],raw['W1'][h:]) for h in (0,1)};assert all(a['minimum']==4 for a in analyses.values())
    return dict(seed=seed,key=key,key_sha256=sha(canonical(key)),decks=decks,words=words,raw=raw,insertion_before_base_input=cuts,analyses=analyses)

def main():
    corpuspath=R/'data/corpus.json';corpus=json.loads(corpuspath.read_bytes());rows=corpus['full'];assert sum(map(len,rows.values()))==1036
    tiny=[v for size in range(5) for v in itertools.product(range(2),repeat=size)];tiny_count=0
    for a,b in itertools.product(tiny,repeat=2):assert bounds(a,b)['minimum']==oracle(a,b);tiny_count+=1
    fixtures=[plant(rows,357001+i) for i in range(6)]
    ctrlpath=R/'experiments/omission_actual/inputs.json';ci=json.loads(ctrlpath.read_bytes());ctrl=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    result=dict(corpus_sha256=sha(corpuspath.read_bytes()),control_sha256=sha(ctrlpath.read_bytes()),tiny_cases=tiny_count,fixtures=fixtures,cases=[])
    for label,data in [('actual',rows),('control',ctrl)]:
        for h in (0,1):
            answer=bounds(data['E1'][h:],data['W1'][h:]);result['cases'].append(dict(input=label,raw_start=h,analysis=answer));print(label,h,answer['minimum'],answer['path'],flush=True)
    result['code_sha256']=sha(Path(__file__).read_bytes());result['plan_sha256']=sha((P/'PLAN.md').read_bytes())
    (P/'result.json').write_bytes(canonical(result)+b'\n')

if __name__=='__main__':main()
