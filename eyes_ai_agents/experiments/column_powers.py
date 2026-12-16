from column_orbit import *
from math import gcd
Q=Path(__file__)
def orbit(eq):
    adj={}
    for x,y,d in eq:
        adj.setdefault(x,[]).append((y,d))
        adj.setdefault(y,[]).append((x,-d))
    seen={};out={}
    for c in adj:
        if c in seen:continue
        pos={c:0};seen[c]=1;q=[c];r=0
        for x in q:
            for y,d in adj[x]:
                if y in pos:r=gcd(r,pos[x]+d-pos[y])
                else:q.append(y);pos[y]=pos[x]+d;seen[y]=1
        if len(set(pos.values()))<len(pos):return None
        if r and (r<len(q) or len({p%r for p in pos.values()})<len(q)):return None
        for x in q:out[x]=(pos,r)
    return out
def scan(dat,eq=base):
    scores={i:[-1,[]] for i in [None]+test}
    def dfs(j,chosen,e):
        if len(chosen)+len(optional)-j<min(x[0] for x in scores.values()):return
        g=orbit(e)
        if g is None:return
        if j==len(optional):
            for i,z in scores.items():
                if i in chosen or z[0]>len(chosen):continue
                if len(chosen)>z[0]:z[:]=[len(chosen),[]]
                z[1].append((chosen,g))
            return
        i=optional[j]
        dfs(j+1,chosen+[i],e+col(dat[i]))
        dfs(j+1,chosen,e)
    dfs(0,[],eq)
    calls=[]
    for i in test:
        for a,b in itertools.permutations(range(4),2):
            x=dat[i][a];d=off[b]-off[a]
            votes=set()
            for u,st in scores[i][1]:
                g,r=st.get(x,({x:0},0))
                votes.add(next((j for j,t in g.items() if ((t-g[x]-d)%r==0 if r else t-g[x]==d)),None))
            if len(votes)==1 and None not in votes:calls.append([i,a,b,votes.pop(),dat[i][b]])
    return dict(maximum=len(full)+scores[None][0],optima=[x for x,s in scores[None][1]],calls=calls,sets={str(i):[x for x,s in z[1]] for i,z in scores.items()})

if __name__=='__main__':
    r=scan(data)
    prev=json.loads(P.with_suffix('.json').read_bytes())['target']
    assert r['calls']==prev['calls'] and r['optima']==prev['optima']
    names={','.join(map(str,u)) for sets in r['sets'].values() for u in sets}
    assert names==set(prev['keys'])
    for name,deck in prev['keys'].items():
        assert sorted(deck)==list(range(83))
        def head(k,i):return (deck.index(D[k][i])-i//5)%83
        for k,row in D.items():
            assert all(deck[(head(k,i)+i//5)%83]==x for i,x in enumerate(row))
        assert all(head(*u)==head(*v) for u,v,d in fixed)
        chosen=full+list(map(int,name.split(',')))
        assert all(len({head(*u) for u in cells[i]})==1 for i in chosen)
    bad=[]
    for k in range(1,len(optional)+1):
        for u in itertools.combinations(optional,k):
            if any(set(v).issubset(u) for v in bad):continue
            if orbit(base+sum([col(data[i]) for i in u],[])) is None:bad.append(u)
    repairs=next(v for k in range(16) if (v:=[t for t in itertools.combinations(optional,k) if all(set(t).intersection(b) for b in bad)]))
    assert {tuple(i for i in optional if i not in t) for t in repairs}==set(map(tuple,r['optima']))
    failed=[];calls=[]
    st=orbit(base)
    for i in optional:
        for a,b in itertools.permutations(range(4),2):
            x,y=data[i][a],data[i][b]
            d=off[b]-off[a]
            if a<b and orbit(base+[(x,y,d)]) is None:
                failed.append([i,a,b])
            if not (cells[i][a] in anch and cells[i][b] in anch) and x in st:
                g,_=st[x]
                calls.extend([i,a,b,j,y] for j in g if g[j]-g[x]==d)
    print(bad,repairs,failed,calls)
    out=dict(sha256={p.name:sha(p.read_bytes()) for p in (C,P,P.with_suffix('.json'),Q,Q.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive. W1 i, E2 i+5, W1 i+30, E2 i+40',target=r,conflicts=bad,repairs=repairs,failed_pairs=failed,anchor_calls=calls)
    Q.with_suffix('.json').write_text(json.dumps(out,indent=1)+'\n')
