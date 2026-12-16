"""Common raw25 entry; exhaustive E2 approach, one fixed W1 approach."""
from pathlib import Path
import hashlib,itertools,json,random
import numpy as np
from numba import njit
import seeded_passage_tied_completion as tied
from seeded_passage_tied_completion import base

@njit
def scan(level,code,q,dom,eapp,ea,wa,ws,groups,coords,reverse,rows,cls,out):
    if level==len(eapp):
        rel=np.argsort(q)[ws]
        for c,b in zip(wa,ea):
            a=groups[c];g=groups[b]
            valid=False
            for i in range(83):
                if dom[a,i]:
                    h=reverse[b,rel[coords[c,i]]]
                    if h>=0 and dom[g,h] and (a!=g or i==h):
                        valid=True
                        break
            if not valid:return
        out.append(code)
        return
    c=eapp[level]
    a=groups[c]
    saved=dom[a].copy()
    for j in range(3):
        live=False
        for i in range(83):
            dom[a,i]=saved[i] and cls[q[coords[c,i]]]==j
            if dom[a,i]:live=True
        if live:scan(level+1,code*3+j,rows[j,q],dom,eapp,ea,wa,ws,groups,coords,reverse,rows,cls,out)
    dom[a]=saved

def exact(body,eb,ws,word,rows,cls,bridges=None):
    def forward(q,j):return [rows[j][v] for v in q]
    def rel(a,b):
        bi=sorted(range(83),key=b.__getitem__)
        return [bi[x] for x in a]
    def apply(dom,q,c,j):
        dom[c]&=sum(1<<p for p,v in enumerate(q) if cls[v]==j)
        return forward(q,j)
    full=(1<<83)-1
    dom=[full]*83
    qi=list(range(83))
    for c,j in zip(body[:7],ws):qi=apply(dom,qi,c,j)
    before=qi
    for c,j in zip(body[7:32],word):qi=apply(dom,qi,c,j)
    after=qi
    wa=body[7:32]
    ea=eb[12:]
    survivors=0
    pair_count=0
    caps=0
    wcap=0
    found=None
    for bridge in (itertools.product(range(3),repeat=5) if bridges is None else bridges):
        d=dom.copy()
        q=after
        for c,j in zip(body[32:37],bridge):q=apply(d,q,c,j)
        wmap=rel(before,q)
        links=[(c,b,wmap) for c,b in zip(wa,body[37:])]
        gs=tied.components(d,links)
        status,_,_=tied.solve(gs,[],rows,cls,100000)
        if status=='no':continue
        if status=='unknown':wcap+=1
        survivors+=1
        group=np.zeros(83,dtype=np.int64)
        coords=np.zeros((83,83),dtype=np.int64)
        inverse=np.full((83,83),-1,dtype=np.int64)
        domains=np.zeros((len(gs),83),dtype=np.bool_)
        for g,opts in enumerate(gs):
            for i,(_,m) in enumerate(opts):
                domains[g,i]=True
                for c,p in m.items():
                    group[c]=g;coords[c,i]=p;inverse[c,p]=i
        codes=[-1]
        scan(0,0,np.arange(83),domains,np.asarray(eb[:12]),np.asarray(ea),np.asarray(wa),np.asarray(before),
             group,coords,inverse,np.asarray(rows),np.asarray(cls),codes)
        pair_count+=len(codes)-1
        for code in codes[1:]:
            path=tuple(code//3**i%3 for i in reversed(range(12)))
            dd=d.copy()
            qe=list(range(83))
            for c,j in zip(eb,path):qe=apply(dd,qe,c,j)
            pair=rel(before,qe)
            allg=tied.components(dd,links+[(c,b,pair) for c,b in zip(wa,ea)])
            st,_,pos=tied.solve(allg,[],rows,cls,100000)
            if st=='unknown':caps+=1
            if pos is None:continue
            wh=base.replay(body,pos,rows,cls)
            eh=base.replay(eb,pos,rows,cls)
            assert base.encrypt(wh,pos,rows,cls)==body and base.encrypt(eh,pos,rows,cls)==eb
            assert wh[7:32]==wh[37:]==eh[12:]
            found=dict(root=pos,wbridge=bridge,eapproach=path,heads=eh[12:])
            break
        if found:break
    return dict(wbridge_examined=survivors,individually_compatible_pairs_examined=pair_count,witness=found,packing_caps=caps,wcap=wcap)

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes'];legal=[h for h in range(83) if cls[h]>=0]
    out={}
    for name,deck in [('original',original),('alternate',new)]:
        root=sorted(range(83),key=deck.__getitem__)
        hs=base.replay(data['W1'][1:57],root,rows,cls)
        ws=[cls[h] for h in hs[24:31]]
        word=[cls[h] for h in hs[31:]]
        pr=random.Random(2056)
        plant=pr.sample(range(83),83)
        w=base.encrypt(hs[24:]+pr.choices(legal,k=5)+hs[31:],plant,rows,cls)
        e=base.encrypt(pr.choices(legal,k=12)+hs[31:],plant,rows,cls)
        for tag,a,b in [('plant',w,e),('target',data['W1'][25:87],data['E2'][25:62])]:
            r=exact(a,b,ws,word,rows,cls)
            print(name,tag,{k:(bool(v) if k=='witness' else v) for k,v in r.items()},flush=True)
            if tag=='plant':assert r['witness']
            out[name+'_'+tag]=r
        info=json.loads((base.HERE/'four_copy_joint_bridge_slots.json').read_bytes())['results'][name+'_target']
        # A four-copy solution must already pass N2055 with independent entries.
        # This reduced bridge list can exclude four-copy fits, not all three-copy fits.
        valid=sorted({tuple(c//3**i%3 for i in range(5)) for c,_ in info['pairs']})
        variants=[]
        for i in range(7):
            for j in range(3):
                if j==ws[i]:continue
                wp=ws.copy()
                wp[i]=j
                r=exact(data['W1'][25:87],data['E2'][25:62],wp,word,rows,cls,valid)
                variants.append(dict(index=i,value=j,result=r))
        out[name+'_one_change']=variants
        print(name,'one change',sum(v['result']['witness'] is not None for v in variants),
              'unresolved',sum(v['result']['packing_caps'] for v in variants),flush=True)
    files=[base.HERE/'four_copy_joint_bridge_slots.json',base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,scope='Raw common entry25. W1[25:87),E2[25:62); common 25 heads; fixed W1 approach/interior classes only. All target exposed. Stops at first physical witness; otherwise exhaustive unless indicated.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

