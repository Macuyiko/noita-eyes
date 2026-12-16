"""Absolute component placements: enforce the physical predecessor wherever known."""
import hashlib
import json
from pathlib import Path
import numpy as np
from paperclip_sparse37 import CORPUS, ties, replay, search, lookup

def compile_blocks(data,s,edges):
    from collections import defaultdict
    adj=defaultdict(list)
    for es in edges.values():
        for (k,t),(j,u) in es:
            a,b=data[k][t],data[j][u]
            adj[a].append((b,(u-t)*s))
            adj[b].append((a,(t-u)*s))
    seen=set()
    blocks=[]
    for a in range(83):
        if a in seen:continue
        order=[a]
        seen.add(a)
        for x in order:
            for y,_ in adj[x]:
                if y not in seen:seen.add(y);order.append(y)
        rows=[]
        def extend(p):
            if len(p)==len(order):
                rows.append([p[x] for x in order])
                return
            x=order[len(p)]
            vals=set(range(83))-set(p.values())
            for y,d in adj[x]:
                if y in p:vals&={(p[y]-d+j)%83 for j in (-1,0,1)}
            for v in vals:extend(p|{x:v})
        extend({a:0})
        r=(np.array(rows,dtype=np.int16)[:,None,:]+np.arange(83,dtype=np.int16)[None,:,None]).reshape(-1,len(order))%83
        pos={x:r[:,i] for i,x in enumerate(order)}
        masks=np.zeros((len(r),6),np.uint64)
        valid=np.ones(len(r),bool)
        def put(col,v,when=True):
            for high in (0,1):
                bits=np.uint64(1)<<((v%64).astype(np.uint64))
                masks[:,col+high]|=np.where((v//64==high)&when,bits,np.uint64(0))
        for x in order:put(0,pos[x])
        # Each predecessor starts with a range of possible ranks inside [0,82].
        # Nonzero-offset ties force one predecessor before/after the card.
        allowed={}
        # Maintain arbitrary circular interval intersections as 83 Boolean columns.
        ranks=np.arange(83,dtype=np.int16)
        def restrict(p,c,t,require,before):
            if p in pos:
                valid[:]&=~require|((((pos[p]-s*t)%83 < (pos[c]-s*t)%83))==before)
                return
            if p not in allowed:allowed[p]=np.ones((len(r),83),bool)
            ok=((ranks-s*t)%83)[None,:]<((pos[c]-s*t)%83)[:,None]
            allowed[p]&=(~require[:,None])|(ok==before)
        for es in edges.values():
            for (k,t),(j,u) in es:
                x,y=data[k][t],data[j][u]
                if x not in pos:continue
                v=(pos[x]-s*(t-1))%83
                w=(pos[y]-s*(u-1))%83
                valid&=abs(w-v)<=1
                for sign in (-1,1):
                    req=w-v==sign
                    put(4,np.minimum(v,w),req)
                    restrict(data[k][t-1],x,t-1,req,sign<0)
                    restrict(data[j][u-1],y,u-1,req,sign>0)
        for p,domain in allowed.items():
            for col in pos.values():domain[np.arange(len(r)),col]=False
            valid&=domain.any(axis=1)
        for seq in data.values():
            for t,(p,x) in enumerate(zip(seq,seq[1:])):
                if x not in pos:continue
                v=(pos[x]-s*t)%83
                put(2,v)
                if p in pos:
                    put(4,v-(((pos[p]-s*t)%83)<v))
                elif p in allowed:
                    before=((ranks-s*t)%83)[None,:]<v[:,None]
                    put(4,v,~(allowed[p]&before).any(axis=1))
                    put(4,np.maximum(v-1,0),~(allowed[p]&~before).any(axis=1))
                else:
                    put(4,v,v==0)
                    put(4,np.maximum(0,v-1),v==82)
        blocks.append((order,np.unique(masks[valid],axis=0)))
    return sorted(blocks,key=lambda b:(-len(b[0]),len(b[1])))

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    filename=Path(__file__).with_name('paperclip_alphabet_witness.json')
    w=json.loads(filename.read_bytes())['best']
    replay(data,w)
    out={}
    files=[Path(__file__),CORPUS,filename]+[Path(__file__).with_name(f'paperclip_{x}.py') for x in ('sparse37','alphabet_bound','hidden_predecessor','three_distances')]
    for s in (22,13,35,48,61,70):
        blocks=compile_blocks(data,s,e)
        if s==w['rate']:
            def split(mask):return np.array([mask&((1<<64)-1),mask>>64],np.uint64)
            h=split(sum(1<<j for j in w['heads']))
            for labels,rows in blocks:
                occ=split(sum(1<<w['ranks'][x] for x in labels))
                assert ((rows[:,:2]==occ).all(axis=1)&((rows[:,4:]&~h)==0).all(axis=1)).any()
        arrays=[a for _,a in blocks]
        nodes=np.zeros(len(arrays),np.int64)
        status=search(arrays,0,*([np.uint64(0)]*6),lookup(),37,nodes,300000000)
        out[s]=dict(status=int(status),nodes=nodes.tolist(),placements=[len(a) for a in arrays],labels=[x for x,_ in blocks])
        print(s,status,sum(nodes),[len(a) for a in arrays[:3]],flush=True)
        Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cap=37,coordinates='raw zero-based header-inclusive; origin zero at raw1',results=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
if __name__=='__main__':main()
