import json,itertools,hashlib
from pathlib import Path
from functools import lru_cache
from hold2_align_audit import G,weak,impossible,r,corp
src=Path(__file__)
def f(ext):return src.with_name('hold2_surv'+ext)
z=json.loads(f('.json').read_bytes())
sets=[]
for cut in z['cuts']:
    assert impossible(tuple(map(tuple,cut)))
    sets.append({(k,j)for k,l,u in cut for j in range(l,u)}-weak)
for start in (19,23):sets.append({('H3',i)for i in range(start,start+3)})
hit={x:sum(1<<j for j,s in enumerate(sets) if x in s)for x in set.union(*sets)}
@lru_cache(None)
def branch(bits):return sorted(min((s for j,s in enumerate(sets)if bits>>j&1),key=len))
@lru_cache(None)
def cost(bits):
    if not bits:return 0
    return 1+min(cost(bits&~m)for m in {hit[x] for x in branch(bits)})
def visit(b,ban,mask):
    if not b:
        yield mask;return
    for x in branch(b):
        if x not in ban and cost(b&~hit[x])==cost(b)-1:
            yield from visit(b&~hit[x],ban,mask|{x})
        ban=ban|{x}
def trans(mask):
    parent={}
    def root(a):
        if a not in parent:parent[a]=a
        if parent[a]!=a:parent[a]=root(parent[a])
        return parent[a]
    diff=[]
    for k,(a,i,b,j,n)in r['windows'].items():
        for t in range(n):
            x,y=(a,i+t),(b,j+t)
            if (k,t)in mask:diff.append((x,y))
            else:parent[root(x)]=root(y)
    return all(root(x)!=root(y)for x,y in diff)
def runs(mask):
    for k,g in G.items():
        l=0
        for i in range(len(g)+1):
            if i==len(g)or(k,i)in mask:
                if i>l:yield k,l,i
                l=i+1
def audit(mask):
    seg=list(runs(mask))
    if any(impossible((c,))for c in seg)or any(impossible(p)for p in itertools.combinations(seg,2)):return False
    # Express positions on a spanning forest as vectors of run shifts.
    adj={}
    for i,(k,l,u) in enumerate(seg):
        for x,y in G[k][l:u]:
            adj.setdefault(x,[]).append((y,i,1));adj.setdefault(y,[]).append((x,i,-1))
    coord={};cycles=[];dups=None
    for x in adj:
        if x in coord:continue
        L=[x];coord[x]=[0]*len(seg)
        for t in L:
            for y,i,sg in adj[t]:
                v=coord[t][:];v[i]+=sg
                if y not in coord:coord[y]=v;L.append(y)
                else:cycles.append([a-b for a,b in zip(v,coord[y])])
        if len(L)>1:dups=L[:2]
    # A specific pair in the same component must collide in both fields.
    a,b=dups
    for p in (2,41):
        A=[row[:] for row in cycles]
        v=[i-j for i,j in zip(coord[a],coord[b])]
        for j in range(len(v)):
            idx=next((k for k,x in enumerate(A) if x[j]%p),None)
            if idx is None:continue
            u=A.pop(idx);inv=pow(u[j],-1,p)
            for x in A+[v]:
                if x[j]%p:
                    m=x[j]*inv%p
                    for i in range(len(x)):x[i]=(x[i]-m*u[i])%p
        assert not any(x%p for x in v)
    return True
if __name__=='__main__':
    b=(1<<len(sets))-1
    assert cost(b)==11
    masks=list(visit(b,set(),set()));print(len(masks),flush=True)
    ans=[x for x in masks if trans(x)]
    ok=[v for v in ans if audit(v)]
    print(len(ans),len(ok))
    old=json.loads(f('_masks.json').read_bytes())
    assert len(ans)==56 and len(ok)==32 and all({(k,t)for k,v in m.items() for t in v} in ok for m in old['masks'])
    data=[p for p in src.parent.glob('hold2_surv*')if p.is_file()and p!=src.with_suffix('.json')]
    data+=[corp]+[src.with_name(x+'.py')for x in ('hold2_align','hold2_align_audit','hold2_sched','hold_class','branch_phase','branch_min')]+[src.with_name('hold2_align.json')]
    src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,end), five exposed alignments',covers=len(masks),trans=len(ans),checked=len(ok),hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in data}),indent=2))
