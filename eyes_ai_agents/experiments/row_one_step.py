"""Projection onto two reads at every start plus specified one-step images."""
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_three_distances import WINDOWS
import hashlib,json,random
from collections import Counter
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
def solve(rs,base,edges,width=None):
    if len(dict(edges))!=len(set(edges)) or len(set(dict(edges).values()))!=len(dict(edges)):return dict(status='map conflict')
    m=cp_model.CpModel()
    def vec():return [m.new_bool_var('') for _ in range(83)]
    H,f,L,R,D=[vec() for _ in range(5)]
    m.add(f[base]==0)
    if width:m.add(sum(H)==width)
    for T in (L,R):m.add(sum(T)==sum(H))
    for i in range(83):
        m.add_bool_xor([L[i],R[i],D[i].Not()])
        m.add_bool_or([H[i].Not(),f[i],L[i].Not()])
        m.add_bool_or([H[i].Not(),f[i].Not(),R[i].Not()])
    for r in rs:
        x=r[0];m.add(H[x]==1)
        if len(r)>1:
            y=r[1]
            m.add_bool_or([f[x],L[y]])
            m.add_bool_or([f[x].Not(),R[y]])
    for x,y in edges:m.add(L[x]==H[y])
    starts={r[0] for r in rs}
    active=starts & {r[1] for r in rs if len(r)>1}
    active.update(x for x,y in edges if x in starts and y in starts)
    m.add(sum(D)>=2*((len(active)+1)//2))
    for x in active:m.add(D[x]==1)
    m.minimize(sum(D))
    s=cp_model.CpSolver();s.parameters.num_search_workers=4;s.parameters.max_time_in_seconds=3
    st=s.solve(m);ans=dict(status=s.status_name(st))
    if st not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return ans
    h,flag,l,r=[[s.value(x) for x in v] for v in (H,f,L,R)]
    partial=dict(edges)
    for val in (0,1):
        a=[i for i in range(83) if l[i]==val and i not in partial]
        b=[i for i in range(83) if h[i]==val and i not in partial.values()]
        partial.update(zip(a,b,strict=True))
    a=[partial[i] for i in range(83)];b=a.copy()
    for x,y in zip([i for i in range(83) if l[i]>r[i]],[i for i in range(83) if l[i]<r[i]],strict=True):
        b[x],b[y]=b[y],b[x]
    assert sorted(a)==sorted(b)==list(range(83)) and flag[base]==0
    assert all(not h[(a,b)[flag[i]][i]] for i in range(83) if h[i])
    assert all(h[v[0]] and (len(v)==1 or h[(a,b)[flag[v[0]]][v[1]]]) for v in rs)
    assert all(a[x]==y for x,y in edges)
    dist=sum(x!=y for x,y in zip(a,b))
    assert dist==s.value(sum(D))
    key=[h,flag,a,b]
    ans.update(distance=dist,K=sum(h),key=key,key_hash=hashlib.sha256(bytes(sum(key,[]))).hexdigest())
    return ans
def main():
    data=json.loads(C.read_bytes())['full']
    parent={}
    def root(x):
        while x in parent:x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS.values():
        ps=list(zip(data[a][s:s+n],data[b][t:t+n]))
        for j,p in enumerate(ps):
            if ps.count(p)>1:
                u,v=root((a,s+j)),root((b,t+j))
                if u!=v:parent[u]=v
    anchors=[i for i in range(78,87) if root(('W1',i))==root(('E2',i-25))]
    print('anchors',anchors)
    results=[]
    for h in range(2):
        for shift in range(26):
            rs=[]
            for row in data.values():
                cuts=[h]+[j for j in range(h+1,len(row)) if j%26==shift]+[len(row)]
                rs.extend(row[a:b] for a,b in zip(cuts,cuts[1:]))
            start=78+shift if shift<=16 else 52+shift
            base=data['E2'][start-26]
            pairs=list(zip(data['E2'][start-25:start-16],data['W1'][start:start+9]))
            assert len(pairs)==9
            subsets={'nine':list(range(9))}
            if not shift:
                subsets.update(weak=[0],sync=[i-78 for i in anchors],through5=list(range(6)),through7=list(range(8)))
            for name,which in subsets.items():
                edges=[pairs[i] for i in which]
                for width in (None,37):
                    ans=solve(rs,base,edges,width)
                    if not shift:print(h,name,width,ans['status'],ans.get('distance'))
                    results.append(dict(h=h,shift=shift,start=start,name=name,width=width,base=base,edges=edges,**ans))
    rng=random.Random(2126);plants=[]
    for _ in range(12):
        h=set(rng.sample(range(83),37));outside=sorted(set(range(83))-h)
        a=dict(zip(sorted(h),rng.sample(outside,37)))
        a.update(zip(outside,sorted(set(range(83))-set(a.values()))))
        a=[a[x] for x in range(83)];b=a[:]
        for j in range(8):
            x,y=rng.sample(range(83),2);b[x],b[y]=b[y],b[x]
        f=[rng.randrange(2) if b[x] not in h else 0 for x in range(83)]
        base=rng.choice([x for x in sorted(h) if not f[x]])
        rr=[]
        for x in sorted(h):
            m=(a,b)[f[x]];rr.append([x,m.index(rng.choice(sorted(h)))])
        ed=[(x,a[x]) for x in rng.sample(range(83),9)]
        z=solve(rr,base,ed,37)
        assert z['distance']<=sum(x!=y for x,y in zip(a,b))
        plants.append(hashlib.sha256(bytes(sorted(h)+f+a+b)).hexdigest())
    print(Counter((z['status'],z.get('distance')) for z in results if z['shift']))
    P.with_suffix('.json').write_text(json.dumps(dict(results=results,anchors=anchors,plants=plants,seed=2126,coordinates='raw zero-based header inclusive. W1[start:start+9) and E2[start-25:start-16); s>0 artificial shifted alignment controls only. All exposed. Only first two reads per segment and shuffle images enforced.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (P,C,P.with_name('paperclip_three_distances.py'))})))
if __name__=='__main__':main()

