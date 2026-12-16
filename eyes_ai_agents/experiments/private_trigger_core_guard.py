"""Single-trigger sparse placements checked against within-component structural guards."""
from pathlib import Path
import hashlib
import json
from itertools import combinations
import numpy as np
from numba import njit
from private_trigger_cores import FULL,trim,partition,relations,analyze,P

HERE=Path(__file__).resolve().parent

@njit
def scan(support,sizes,groups,a_legal,L,values,pairs,only_slope,origin,fixed):
    n=len(L)
    flag=np.zeros(n,np.int64)
    for i in support:
        for j in range(sizes[i]):flag[groups[i,j]]=1
    cum=np.zeros(n,np.int64)
    for t in range(n):
        if t!=0 and t!=origin:cum[t]=cum[t-1]+flag[t-1]
    key=np.array([cum[origin+74]-cum[origin+39],cum[64]-cum[34],
                  cum[origin+35]-cum[origin+1]-cum[30]+cum[1]])
    legal=np.ones(P,np.uint8)
    if only_slope>=0:
        legal[:]=0;legal[only_slope]=1
    for g0,g1,g2 in a_legal:
        slope=(35*g0+30*g1+5*g2)%P
        v=(g0*key[0]+g1*key[1]+g2*key[2])%P
        if slope==0:
            if v==0:return 0,0
        else:legal[-v*fixed[slope]%P]=0
    before=legal.sum()
    if not before:return 0,0
    # zero ordinary cut cannot structurally prevent a repeated ordinary input.
    legal[0]=0
    # A zero special cut would emit the trigger card twice on input 0,0.
    legal[P-1]=0
    C=np.empty(n,np.int64)
    for i in range(n):
        C[i]=(values[i,0]*key[0]+values[i,1]*key[1]+values[i,2]*key[2]-cum[i]+cum[1 if i<origin else origin+1])%P
    for i,j in pairs:
        # A card emitted from head h moves to h-(a+flag[i]).
        for u,v in ((i,j),(j,i)):
            slope=(L[u]-L[v]-1)%P
            delta=(C[u]-C[v]-flag[u])%P
            if slope==0:
                if delta==0:return before,0
            else:legal[-delta*fixed[slope]%P]=0
    return before,legal.sum()

def pinned_test(rows,wins,var,components,tr,a):
    count={}
    for p,row in rows.items():
        value=0
        for t in range(len(row)):
            count[p,t]=value;value+=int((p,t) in tr)
    tick={u:(a*(u[1]-1)+k-count[u[0],1])%P for u,k in count.items()}
    dv=np.array([(tick[q,s]-tick[p,t])%P for p,t,q,s,n in wins[1:]])
    offsets={}
    for p,t in tr:
        u=(p,rows[p][t]);comp=components[u]
        shift=(tick[p,t]-int(var[u]@dv))%P
        if comp in offsets and offsets[comp]!=shift:return False
        offsets[comp]=shift
    heads={0};landed={(-a-1)%P};used={}
    for (p,t),phase in tick.items():
        u=(p,rows[p][t]);comp=components[u]
        if comp not in offsets:continue
        pos=(offsets[comp]+int(var[u]@dv))%P
        if used.get((p,pos),u)!=u:return False
        used[p,pos]=u
        head=(pos-phase)%P
        if (head==0)!=((p,t) in tr):return False
        heads.add(head);landed.add((head-a-int((p,t) in tr))%P)
    if not heads.isdisjoint(landed):return False
    free_components={}
    for (p,t),phase in tick.items():
        u=(p,rows[p][t]);comp=components[u]
        if comp in offsets:continue
        local=int(var[u]@dv)%P
        item=free_components.setdefault(comp,(set(),set()))
        item[0].add((p,local));item[1].add((local-phase)%P)
    pool=[];domains=[]
    for slots,reads in sorted(free_components.values(),key=lambda z:-len(z[1])):
        domain=0
        for shift in range(P):
            if any((p,(v+shift)%P) in used for p,v in slots):continue
            translated={(v+shift)%P for v in reads}
            if 0 in translated or translated&landed:continue
            if any((h-a)%P in heads for h in translated):continue
            domain|=1<<shift
        if not domain:return False
        domains.append(domain);pool.append((slots,reads))
    allbits=(1<<P)-1
    compat=[{} for _ in pool]
    for j,(slots,reads) in enumerate(pool):
        for i,(ss,rr) in enumerate(pool[:j]):
            # shift[j]-shift[i] causes a card collision or a forbidden
            # pair of readable heads; every unpinned read is ordinary.
            bad={(x-y)%P for p,x in ss for q,y in slots if p==q}
            bad.update((x-y+z)%P for x in rr for y in reads for z in (a,-a))
            if not bad:continue
            allowed=set(range(P))-bad
            if not allowed:return False
            compat[i][j]=sum(1<<d for d in allowed)
            compat[j][i]=sum(1<<((-d)%P) for d in allowed)
    def spread(ds,queue):
        queue=list(queue)
        while queue:
            i=queue.pop()
            for j,mask in compat[i].items():
                if ds[i].bit_count()+mask.bit_count()>P:continue
                possible=0;bits=ds[i]
                while bits:
                    one=bits&-bits;bits-=one
                    shift=one.bit_length()-1
                    possible|=((mask<<shift)|(mask>>(P-shift)))&allbits
                    if ds[j]&~possible==0:break
                new=ds[j]&possible
                if not new:return False
                if new!=ds[j]:
                    ds[j]=new;queue.append(j)
        return True
    if not spread(domains,range(len(pool))):return False
    # A surviving arc-consistent assignment is only a necessary result.
    return True

def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows={p:data[p] for p in ('W1','E2')}
    wins=[FULL[0]]+[trim(rows,w) for w in FULL[1:]]
    _,edges=relations(rows,wins)
    _,parts,_=analyze(edges,3)
    neq=np.array([v-u for part in parts for (p,c),u in part.items() for (q,d),v in part.items() if p==q and c<d])
    groups=partition(rows,wins);origin=len(rows['W1'])
    def idx(p,t):return t if p=='W1' else origin+t
    sizes=np.array(list(map(len,groups)));arr=np.zeros((len(groups),max(sizes)),np.int64)
    for i,g in enumerate(groups):
        for j,(p,t) in enumerate(g):arr[i,j]=idx(p,t)
    var={};components={}
    for i,part in enumerate(parts):
        for u,v in part.items():var[u]=v;components[u]=i
    vs=[];ls=[];comps=[]
    for p,row in rows.items():
        for t,c in enumerate(row):
            u=(p,c)
            if u not in var:
                var[u]=np.zeros(3,np.int64);components[u]=max(components.values())+1
            v=var[u];vs.append(v);ls.append((v@[35,30,5]-(t-1))%P);comps.append(components[u])
    vs=np.array(vs);ls=np.array(ls)
    pairs=np.array([(i,j) for i,j in combinations(range(len(ls)),2) if comps[i]==comps[j]])
    rng=np.random.default_rng(1681)
    # Independent numerical guard evaluation for a random sample of trigger tapes.
    fixed=np.array([0]+[pow(i,-1,P) for i in range(1,P)])
    def go(s):
        return scan(np.array(s,np.int64),sizes,arr,neq,ls,vs,pairs,-1,origin,fixed)
    def sels(k,start,path):
        if not k:yield path;return
        for i in range(start,len(groups)):
            if sizes[i]<=k:yield from sels(k-sizes[i],i+1,path+[i])
    out=[]
    for k in range(5):
        total=before=after=pinned=0;examples=[]
        for support in sels(k,0,[]):
            if total==1500000:break
            total+=1
            a,b=go(support);before+=a;after+=b
            if b:
                for adv in range(1,P-1):
                    _,live=scan(np.array(support,np.int64),sizes,arr,neq,ls,vs,pairs,adv,origin,fixed)
                    if live and pinned_test(rows,wins,var,components,{u for i in support for u in groups[i]},adv):
                        pinned+=1
                        if len(examples)<3:examples.append([adv,[groups[i] for i in support]])
        out.append(dict(reads=k,selections=total,locally_valid_slopes=before,guard_survivors=after,pinned_survivors=pinned,examples=examples,capped=total==1500000))
        print(out[-1],flush=True)
        if after or total==1500000:break
    for _ in range(12):
        s=rng.choice(len(groups),size=3,replace=False).tolist()
        triggers={u for i in s for u in groups[i]};counts={}
        for p,row in rows.items():
            n=0
            for t in range(len(row)):
                counts[p,t]=n;n+=int((p,t) in triggers)
        kvec=np.array([counts['E2',74]-counts['E2',39],counts['W1',64]-counts['W1',34],
                      counts['E2',35]-counts['E2',1]-counts['W1',30]+counts['W1',1]])
        n0=n1=0
        for a in range(P):
            moves=a*np.array([35,30,5])+kvec
            if np.any(neq@moves%P==0):continue
            n0+=1
            if a in (0,82):continue
            good=True
            for comp in set(comps):
                h=set();dest=set()
                for p,row in rows.items():
                    for t,c in enumerate(row):
                        if components[p,c]!=comp:continue
                        v=int(var[p,c]@moves-a*(t-1)-counts[p,t]+counts[p,1])%P
                        h.add(v);dest.add((v-a-int((p,t) in triggers))%P)
                if h&dest:good=False;break
            n1+=int(good)
        assert go(s)==(n0,n1)
    # Physical guarded plants use the same plaintext index ties, private
    # random roots and a 16-head window disjoint from all legal next reads.
    plants=[]
    for trial in range(8):
        heads=[int(rng.integers(16)) for group in groups]
        x={cell:heads[i] for i,group in enumerate(groups) for cell in group}
        support=np.array([i for i,h in enumerate(heads) if h==0],np.int64)
        ct={};roots={}
        for p,row in rows.items():
            deck=rng.permutation(P);roots[p]=deck.tolist();ct[p]=[]
            for t in range(len(row)):
                h=x[p,t];ct[p].append(int(deck[h]))
                deck=np.roll(deck,-(17+int(h==0)))
        adj,_=relations(ct,wins)
        paths={};part_id={}
        for u in [(p,c) for p,row in ct.items() for c in row]:
            if u in paths:continue
            label=len(paths);paths[u]=np.zeros(3,np.int64);part_id[u]=label;queue=[u]
            for v in queue:
                for dest,sign,detail in adj.get(v,[]):
                    if dest not in paths:
                        paths[dest]=paths[v].copy()
                        if detail[0]:paths[dest][detail[0]-1]+=sign
                        part_id[dest]=label;queue.append(dest)
        pairs0=np.array([v-u for (p,c),u in paths.items() for (q,e),v in paths.items()
                         if p==q and c<e and part_id[p,c]==part_id[q,e]],np.int64).reshape(-1,3)
        vec=np.array([paths[p,c] for p,row in ct.items() for c in row])
        coef=vec@np.array([35,30,5])-np.array([t-1 for row in ct.values() for t in range(len(row))])
        ids=[part_id[p,c] for p,row in ct.items() for c in row]
        tp=np.array([(i,j) for i,j in combinations(range(len(ids)),2) if ids[i]==ids[j]])
        assert scan(support,sizes,arr,pairs0,coef,vec,tp,17,origin,fixed)==(1,1)
        assert pinned_test(ct,wins,paths,part_id,{cell for cell,h in x.items() if h==0},17)
        plants.append([roots,heads])
    # With no trigger in either W4 or E5 a nonzero constant cut applies.
    # A same-panel card collision in this projection is invariant to scaling.
    from private_period_clock import edges
    from private_phase_joint import equations
    prior=HERE/'private_unit_clock.json'
    allwins=json.loads(prior.read_bytes())['registered']
    east={p:data[p] for p in ('W4','E5')}
    eastwins=[trim(data,allwins[i]) for i in (4,5)]
    _,eastneq=equations(edges(east,eastwins),1)
    assert np.any(eastneq[:,0]==0)
    gaps=[(p,t,s,data[p][t]) for p in ('E3','W3')
          for t,s in combinations(range(len(data[p])),2)
          if data[p][t]==data[p][s] and (s-t)%P in (1,82)]
    assert {q[0] for q in gaps}=={'E3','W3'}
    result=dict(disjoint_trigger_lower_bounds={'W1+E2':5,'W4+E5':1,'E3':1,'W3':1},
                eastern_windows=eastwins,eastern_zero_rows=int(np.sum(eastneq[:,0]==0)),ordinary_gap_witnesses=gaps,
                plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),records=out,scope='Full W1/E2 panels, raw coordinates, opening plus H1/W1S/H5 trimmed cores. Necessary internal differences only. Corpus preexposed.',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_trigger_cores.py',HERE/'private_commuting_passages.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
if __name__=='__main__':main()
