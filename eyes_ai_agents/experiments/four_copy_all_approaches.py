"""Bounded four-copy common-fork census. Coordinates are W1 raw32 deck slots."""
import hashlib
import itertools
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from four_copy_common_fork import scan,base,tied

def step(q,row):
    return [row[x] for x in q]

def constrain(dom,c,q,j,rows,cls):
    dom[c]&=sum(1<<p for p,x in enumerate(q) if cls[x]==j)
    return step(q,rows[j])

def inverse(q):
    return sorted(range(83),key=q.__getitem__)

def digits(code,n):
    return tuple(code//3**i%3 for i in range(n))

def prepare(data,wbody,ebody,word,rows,cls,pairs):
    ident=list(range(83))
    d=[(1<<83)-1]*83
    q=ident
    for c,j in zip(wbody[7:32],word):
        q=constrain(d,c,q,j,rows,cls)
    sets=[]
    for wc in sorted({p[0] for p in pairs}):
        dom=d.copy()
        q2=q
        for c,j in zip(wbody[32:37],digits(wc,5)):
            q2=constrain(dom,c,q2,j,rows,cls)
        links=[(a,b,inverse(q2)) for a,b in zip(wbody[7:32],wbody[37:])]
        gs=tied.components(dom,links)
        status,_,_=tied.solve(gs,[],rows,cls,100000)
        if status=='no':continue
        group=np.zeros(83,dtype=np.int64)
        coords=np.zeros((83,83),dtype=np.int64)
        reverse=np.full((83,83),-1,dtype=np.int64)
        options=np.zeros((len(gs),83),dtype=np.bool_)
        for g,opts in enumerate(gs):
            for i,(_,m) in enumerate(opts):
                options[g,i]=True
                for c,p in m.items():
                    group[c]=g;coords[c,i]=p;reverse[c,p]=i
        sets.append((wc,dom,links,group,coords,reverse,options,sorted(e for w,e in pairs if w==wc)))
    return (wbody,ebody,word,rows,cls,sets)

def initialize(all_tasks):
    global tasks
    tasks=all_tasks

def batch(args):
    name,start,end=args
    w,e,word,rows,cls,sets=tasks[name]
    counts=[0]*5
    witnesses=[]
    ident=list(range(83))
    ra,cl=np.asarray(rows),np.asarray(cls)
    invrows=[inverse(row) for row in rows]
    for code in range(start,end):
        ws=digits(code,7)
        fork=ident
        prefix={}
        for c,j in reversed(list(zip(w[:7],ws))):
            fork=step(fork,invrows[j])
            mask=sum(1<<i for i,v in enumerate(fork) if cls[v]==j)
            prefix[c]=prefix.get(c,(1<<83)-1)&mask
        for wc,dom,links,group,coords,reverse,options,ecodes in sets:
            opts=options.copy()
            for c,mask in prefix.items():
                g=group[c]
                opts[g]&=np.array([bool((mask>>int(x))&1) for x in coords[c]])
            if not opts.any(axis=1).all():continue
            counts[0]+=1
            codes=[-1]
            scan(0,0,np.array(fork),opts,np.array(e[:12]),np.array(e[12:37]),np.array(w[7:32]),np.arange(83),
                 group,coords,reverse,ra,cl,codes)
            counts[1]+=len(codes)-1
            for ec in codes[1:]:
                dd=dom.copy()
                for c,mask in prefix.items():dd[c]&=mask
                path=digits(ec,12)[::-1]
                qe=fork
                for c,j in zip(e[:12],path):qe=constrain(dd,c,qe,j,rows,cls)
                le=links+[(a,b,inverse(qe)) for a,b in zip(w[7:32],e[12:37])]
                status,_,_=tied.solve(tied.components(dd,le),[],rows,cls,100000)
                if status=='no':continue
                counts[2]+=1
                for j in word:qe=step(qe,rows[j])
                for bcode in ecodes:
                    d4=dd.copy()
                    q4=qe
                    for c,j in zip(e[37:47],digits(bcode,10)):
                        q4=constrain(d4,c,q4,j,rows,cls)
                        if not d4[c]:break
                    else:
                        l4=le+[(a,b,inverse(q4)) for a,b in zip(w[7:32],e[47:])]
                        st,_,pos=tied.solve(tied.components(d4,l4),[],rows,cls,1000000)
                        if st=='unknown':counts[3]+=1
                        if pos is None:continue
                        root=step(pos,fork)
                        wh=base.replay(w,root,rows,cls);eh=base.replay(e,root,rows,cls)
                        assert base.encrypt(wh,root,rows,cls)==w and base.encrypt(eh,root,rows,cls)==e
                        assert wh[7:32]==wh[37:]==eh[12:37]==eh[47:]
                        counts[4]+=1
                        witnesses.append(dict(ws=ws,wbridge=wc,eapproach=ec,ebridge=bcode,root=root))
    return name,start,end,counts,witnesses

def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    pairfile=base.HERE/'four_copy_joint_bridge_slots.json'
    old=json.loads(pairfile.read_bytes())['results']
    decks={'original':json.loads(base.H5.read_bytes())['results']['27']['full'],
           'alternate':json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']}
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes'];legal=[h for h in range(83) if cls[h]>=0]
    tasks={}
    controls={}
    for name,deck in decks.items():
        hs=base.replay(data['W1'][1:57],inverse(deck),rows,cls)
        word=[cls[h] for h in hs[31:]]
        tasks[name]=prepare(data,data['W1'][25:87],data['E2'][25:97],word,rows,cls,old[name+'_target']['pairs'])
        pr=random.Random(2057)
        root=pr.sample(range(83),83)
        a,b,u,v=[pr.choices(legal,k=n) for n in (7,12,5,10)]
        w=base.encrypt(a+hs[31:]+u+hs[31:],root,rows,cls)
        e=base.encrypt(b+hs[31:]+v+hs[31:],root,rows,cls)
        def enc(s):return sum(cls[h]*3**i for i,h in enumerate(s))
        plant=prepare(data,w,e,word,rows,cls,[(enc(u),enc(v))])
        initialize({'plant':plant})
        test=batch(('plant',enc(a),enc(a)+1))
        assert test[-1]
        controls[name]=test[-1]
    chunks=[(k,i,min(i+27,2187)) for i in range(0,2187,27) for k in decks]
    result={k:dict(approaches=0,counts=[0]*5,witnesses=[]) for k in decks}
    with ProcessPoolExecutor(max_workers=12,initializer=initialize,initargs=(tasks,)) as pool:
        for idx,(name,a,b,counts,ws) in enumerate(pool.map(batch,chunks)):
            r=result[name]
            r['approaches']+=b-a
            r['counts']=[x+y for x,y in zip(r['counts'],counts)]
            r['witnesses'].extend(ws)
            if (idx+1)%32==0:print('chunks',idx+1,'/',len(chunks),flush=True)
    print({k:(r['approaches'],r['counts']) for k,r in result.items()},flush=True)
    files=[base.SRC,base.SYNC,base.H5,alt,pairfile,Path(__file__),Path(base.__file__),Path(tied.__file__),base.HERE/'four_copy_common_fork.py',base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,controls=controls,counts=['W partials passing prefix masks','E approaches passing individual ties','three-copy positive or unknown','four-copy unresolved','physical four-copy fits'],scope='Raw common entry25. W1[25:87),E2[25:97). Complete W/E approaches, N2055 necessary bridge pairs, fixed seed/layout and two interior class schedules. All exposed.',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

