from tick_swap import *
from fresh_clock import ties,components
from wheel_header_coupling import opening_clauses
from pysat.card import CardEnc
from itertools import product
from functools import lru_cache
B=Path(__file__)
eq=[(u,v) for u,v,_,r in ties(D) if r]
assert len(eq)==60
def layout(d,sign):
    a=[(i-1)%83 for i in range(83)]
    b=a[:];q=[0,d,2*d]
    for i,x in enumerate(q):b[x]=a[q[(i+sign)%3]]
    return a,b
def replay(rows,key,perm,start):
    deck,H,K=key;assert sorted(deck)==list(range(83))
    assert all(perm[h in K][h] not in H for h in H)
    M={}
    for k,row in rows.items():
        state=deck[:]
        for i,c in enumerate(row,start):
            h=M[k,i]=state.index(c);assert h in H
            old=state[:]
            for x,y in enumerate(perm[h in K]):state[y]=old[x]
    assert all(M[u]==M[v]for u,v in eq)
def planted(perm,start,rng):
    root=rng.sample(range(83),83)
    H=sorted(rng.sample([h for h in range(1,82,2) if perm[0][h]==perm[1][h]],37))
    K=rng.sample(H,18)
    inputs={(k,t):rng.choice(H)for k,row in D.items()for t in range(start,len(row))}
    for g in components(eq):
        for u in g:inputs[u]=inputs[g[0]]
    # Identical ciphertext opening even across different header tags.
    rows={};changed={root[i] for i in range(83) if perm[0][i]!=perm[1][i]}
    headers=rng.sample(H,9)
    for k,hdr in zip(D,headers):
        state=root[:];out=rows[k]=[]
        for t in range(start,len(D[k])):
            if not t:h=hdr
            elif t<25:
                if k==next(iter(D)):h=rng.choice([x for x in H if state[x] not in changed])
                else:h=state.index(next(iter(rows.values()))[t-start])
            else:h=inputs[k,t]
            out.append(state[h]);old=state[:]
            for x,y in enumerate(perm[h in K]):state[y]=old[x]
    replay(rows,(root,H,K),perm,start)
    return rows,(root,H,K)
def run(job):
    d,sign,start,ctrl,cap,bits0=job
    perm=layout(d,sign)
    rows={k:r[start:]for k,r in D.items()}
    if ctrl:rows,key=planted(perm,start,random.Random(220300+d*10+2*sign+start))
    a,b=perm
    top=166;cnf=[]
    def new():
        nonlocal top
        top+=1;return top
    root=[[new() for c in a] for h in a]
    for col in zip(*root):cnf.append(list(col))
    for h in range(83):
        f=CardEnc.atmost(root[h],1,top_id=top)
        top=f.nv;cnf.extend(f.clauses)
        cnf.extend(([-1-h,84+h,-1-a[h]],[-1-h,-84-h,-1-b[h]]))
    mux={}
    @lru_cache(None)
    def at(j,c):
        if j<83:return root[j][c]
        v,l,r=mux[j]
        x=at(l,c);y=at(r,c);z=new()
        cnf.extend(([v,-x,z],[v,x,-z],[-v,-y,z],[-v,y,-z]))
        return z
    obs={};events={};memo={():list(range(83))}
    inv=[b.index(i) for i in a]
    for k,row in rows.items():
        pref=()
        for i,c in enumerate(row,start):
            state=memo[pref];pref=pref+(c,)
            line=obs[k,i]=[at(tok,c) for tok in state]
            if pref in memo:
                events[k,i]=bits[pref];continue
            if len(memo)==1:bits={}
            v=events[k,i]=bits[pref]=new()
            for h,x in enumerate(line):cnf.extend(([-x,h+1],[-x,v,-84-h],[-x,-v,84+h]))
            nxt=state[1:]+state[:1]
            for j in (0,d,2*d):
                tok=83+len(mux);mux[tok]=(v,state[j],state[inv[j]])
                nxt[a[j]]=tok
            memo[pref]=nxt
    if not start:
        for i,k in enumerate(rows):
            for l in list(rows)[:i]:
                seen=set()
                for t in range(1,min(len(rows[k]),len(rows[l]))):
                    if rows[k][t]!=rows[l][t]:break
                    seen.add(rows[k][t])
                    affected=[root[j][c] for j in (0,d,2*d)for c in sorted(seen)]
                    for v,w in [(events[k,t],events[l,t]),(events[l,t],events[k,t])]:
                        x,y=events[k,0],events[l,0]
                        cnf.extend(([x,y,-v,w],[-x,-y,-v,w],affected+[-v,w]))
    for u,w in eq:
        for x,y in zip(obs[u]+[events[u]],obs[w]+[events[w]]):cnf.extend(([-x,y],[x,-y]))

    for h in range(83):
        if a[h]==b[h]:cnf.append([-h-1,-1-a[h]])
    # Free binary routes from each slot, for each number of elapsed updates.
    reach=[[(j,) for j in range(83)]]
    for _ in range(max(map(len,rows.values()))):
        reach.append([tuple(sorted({move[z] for z in js for move in perm})) for js in reach[-1]])
    for g in components(eq):
        for u,w in product(g,g):
            if u==w:continue
            k,i=u;l,j=w
            c=rows[k][i-start];e=rows[l][j-start]
            possible=[set() for h in a]
            for z,rs in enumerate(reach[j-start]):
                for h in rs:possible[h].add(z)
            for x,opts in enumerate(reach[i-start]):
                support=set().union(*(possible[h] for h in opts))
                if c!=e:support.discard(x)
                cnf.append([-root[x][c]]+[root[y][e] for y in sorted(support)])
    for k,row in rows.items():
        prev={}
        for i,c in enumerate(row):
            us=prev.get(c)
            t,line=us if us else (0,[r[c]for r in root])
            prev[c]=(i,obs[k,i+start])
            if not i:continue
            for x,opts in enumerate(reach[i-t]):
                if len(opts)<=12:cnf.append([-line[x]]+[h+1 for h in opts])
    for k,j in zip(['E1','E4','W1','W4','E2','E5','E3','W2','W3'],bits0):
        v=events[k,0]
        if ctrl:
            deck,H,K=key
            j=int(deck.index(rows[k][0]) in K)
        cnf.append([v if int(j) else -v])
    at.cache_clear()
    with Cadical195(bootstrap_with=cnf) as s:
        if ctrl:
            deck,H,K=key
            for i,c in enumerate(deck):
                s.add_clause([root[i][c]]);s.add_clause([1+i if i in H else -1-i]);s.add_clause([84+i if i in K else -84-i])
        s.conf_budget(cap);ans=s.solve_limited()
        if ctrl:assert ans
        r=dict(job=job,status=str(ans),stats=s.accum_stats())
        if ans:
            model=set(s.get_model())
            key=[[next(i for i,v in enumerate(row)if v in model) for row in root],[h for h in a if h+1 in model],[h for h in a if h+84 in model]]
            replay(rows,key,perm,start)
            r.update(key=key,digest=sha(json.dumps([rows,key]).encode()))
    print(job,r['status'],r['stats']['conflicts'],flush=True)
    return r
def save(job):
    r=run(job)
    files=[B,Z,source,B.with_name('fresh_clock.py')]
    d,sign,start,ctrl,cap,m=job
    dest=B.with_name(f'step_cube_{d}_{m}_{int(ctrl)}.json')
    dest.write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 full 60 ties. Header bits E1 E4 W1 W4 E2 E5 E3 W2 W3. Plant bits taken from key',results=[r]))+'\n')
if __name__=='__main__':
    ds=[int(v)for v in sys.argv[1:]]
    jobs=[(d,1,0,True,5000,'00')for d in ds]+[(d,1,0,False,200000,m)for d in ds for m in ['00','01','10','11']]
    with ProcessPoolExecutor(min(8,len(jobs))) as pool:list(pool.map(save,jobs))
