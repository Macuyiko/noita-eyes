from pathlib import Path
from collections import deque
import hashlib,json,random

P=Path(__file__).resolve().parent;R=P.parent.parent
W=[('E2',39,71,'E2',74,106),('E4',57,90,'E5',58,91),('E4',68,102,'W4',71,105)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def construction():
    updates=[];heads=[]
    for j in range(31):
        p=list(range(83));a,b,c=2*j,2*j+1,2*j+2;p[a],p[b],p[c]=b,c,a
        updates.append(p);heads.append(b)
    for j in range(7):
        p=list(range(83));a,b=(62+j,63+j) if j<6 else (67,68)
        p[a],p[b]=b,a;a,b=69+2*j,70+2*j;p[a],p[b]=b,a
        updates.append(p);heads.append(a)
    return updates,heads

def components(maps):
    adj=[set() for _ in range(83)]
    for m in maps:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    seen=set();parts=[]
    for x in range(83):
        if x in seen:continue
        stack=[x];seen.add(x);part=[]
        while stack:
            y=stack.pop();part.append(y)
            for z in adj[y]-seen:seen.add(z);stack.append(z)
        parts.append(sorted(part))
    return sorted(parts,key=lambda c:(-len(c),c))

def extract(rows):
    out=[]
    for a,s,e,b,t,u in W:
        m={};rev={}
        for x,y in zip(rows[a][s:e],rows[b][t:u]):
            assert m.get(x,y)==y and rev.get(y,x)==x;m[x]=y;rev[y]=x
        out.append(m)
    return out

def census(rows,pair,h):
    traces={n:[[i,v] for i,v in enumerate(row) if i>=h and v in pair] for n,row in rows.items()}
    failures=[[n,a[0],b[0],a[1]] for n,seq in traces.items() for a,b in zip(seq,seq[1:]) if a[1]==b[1]]
    firsts={n:seq[0][1] for n,seq in traces.items() if seq}
    return dict(traces=traces,violations=failures,firsts=firsts,shared_first=len(set(firsts.values()))<=1)

def fixture():
    gs,heads=construction();assert len(set(heads))==38
    assert all(sorted(g)==list(range(83)) for g in gs)
    assert all(g[heads[b]]!=heads[a] for a,g in enumerate(gs) for b in range(38))
    parts=components([dict(enumerate(g)) for g in gs]);assert sorted(map(len,parts))==[2]*7+[69]
    inverse=[[g.index(i) for i in range(83)] for g in gs]
    D=list(range(83));word=[];cipher=[]
    def emit(a):
        nonlocal D
        cipher.append(D[heads[a]]);word.append(a);D=[D[x] for x in gs[a]]
    for target in range(83):
        pos=D.index(target);q=deque([(pos,[]) ]);seen={pos};found=None
        while q:
            x,path=q.popleft()
            if x in heads:found=(path,heads.index(x));break
            for a,g in enumerate(inverse):
                y=g[x]
                if y not in seen:seen.add(y);q.append((y,path+[a]))
        assert found is not None
        path,a=found
        for b in path:emit(b)
        emit(a);assert cipher[-1]==target
    assert set(cipher)==set(range(83)) and all(a!=b for a,b in zip(cipher,cipher[1:]))
    for j in range(7):assert not census({'plant':cipher},{69+2*j,70+2*j},0)['violations']
    assert census({'bad':[50,3,50]},{50,71},0)['violations']==[['bad',0,2,50]]
    return dict(updates=gs,heads=heads,orbits=parts,input_word=word,ciphertext=cipher)

def main():
    plant=fixture()
    rows=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    maps=extract(rows);parts=components(maps)
    assert sorted(map(len,parts))==[1]*13+[2,68] and [50,71] in parts
    actual={str(h):census(rows,{50,71},h) for h in [0,1]}
    controls=[]
    for seed in range(16):
        rng=random.Random(312000+seed);q=list(range(83));rng.shuffle(q)
        changed={n:[q[v] for v in row] for n,row in rows.items()}
        results={str(h):census(changed,{q[50],q[71]},h) for h in [0,1]}
        for h in ['0','1']:
            assert len(results[h]['violations'])==len(actual[h]['violations'])
            assert results[h]['shared_first']==actual[h]['shared_first']
        controls.append(dict(rename=q,results=results))
    keybytes=json.dumps([plant['updates'],plant['heads']],separators=(',',':')).encode()
    result=dict(hashes={str(p.relative_to(R)):sha(p) for p in [R/'data/corpus.json',P/'PLAN.md',Path(__file__)]},
                windows=W,components=parts,fixture=plant,fixture_key_sha256=hashlib.sha256(keybytes).hexdigest(),
                actual=actual,controls=controls)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Coverage length',len(plant['input_word']))
    for h,c in actual.items():print('h'+h,'violations',len(c['violations']),'first',c['violations'][:1],c['firsts'])

if __name__=='__main__':main()
