"""Constructive opening recovery with one physical slot per card and guarded reads."""
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from stutter_fork_cubes import CORPUS, ROWS, chart, fork, graph_screen
from stutter_slot_support import build
from stutter_opening_backward import mark

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_opening_backward.json'


def search(seq,q,a,d,end,marks):
    inv=pow(a,-1,83)
    def visit(i,k,state):
        if i<0:return k,state,[]
        t=25-len(seq)+i
        for b in (0,1):
            prev=(k-b*d)*inv%83
            h=(pow(a,t-1,83)*q[seq[i]]+prev)%83
            extended=mark(state,h,b,a,d)
            if extended is not None:
                out=visit(i-1,prev,extended)
                if out is not None:
                    start,final,bits=out
                    return start,final,bits+[b]
        return None
    return visit(len(seq)-1,end,marks)


def replay(seq,q,a,d,k,bits,t,hs):
    deck=[None]*83
    for c,z in q.items():deck[(pow(a,t-1,83)*z+k)%83]=c
    assert sorted(deck)==list(range(83))
    for c,b in zip(seq,bits,strict=True):
        h=deck.index(c)
        assert hs[h]==b
        nxt=[None]*83
        for i,v in enumerate(deck):nxt[(a*i+b*d)%83]=v
        deck=nxt
    return deck


def extend_all(key,a,d):
    common=[]
    # Keep the entire fitted key, allow additional readable slots with a
    # globally consistent class, and exhaust the nine-panel prefix tree.
    initial=(0,0,0)
    for h,b in key['heads'].items():initial=mark(initial,h,b,a,d)
    panels=list(ROWS)
    for stop in range(4,26):
        calls=[0]
        def extend(t,i,phases,state):
            if t==stop:return True
            calls[0]+=1
            if calls[0]>50000:return None
            h=(pow(a,t-1,83)*key['q'][ROWS[panels[i]][t]]+phases[i])%83
            for b in (0,1):
                ext=mark(state,h,b,a,d)
                if ext is None:continue
                nxt=phases.copy()
                nxt[i]=(a*nxt[i]+b*d)%83
                result=extend(t+(i+1==len(panels)),(i+1)%len(panels),nxt,ext)
                if result is not False:return result
            return False
        ok=extend(1,0,[key['phase']]*len(panels),initial)
        common.append([stop,ok,calls[0]])
        if ok is not True:break
    return common


def run(job):
    idx,(a,D,signs),(mid,word,k,*_)=job
    rng=random.Random(173100+idx)
    j=2 if a==19 else 1
    d=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    k2,req=fork(a,d,j,mid,list(map(int,word)))
    assert k==k2
    ms,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    # Unconstrained cards are completed by a random bijection after chart fitting.
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in req]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,a,d)
    opening=ROWS['W1'][1:25]
    samples=[opening,opening[12:]+opening[:12]]
    widths=(6,12,24)
    wins=[[0]*3 for _ in samples]
    witnesses={}
    all_layout_extensions=[]
    plants=0
    layouts=0
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        for attempt in range(128):
            if not sat.solve():break
            layouts+=1
            true=set(sat.get_model())
            picked=[(x,vals) for x,vals in choices if x in true]
            sat.add_clause([-x for x,_ in picked])
            q={c:z for _,v in picked for c,z in v.items()}
            missing=sorted(set(range(83))-set(q.values()))
            rng.shuffle(missing)
            q.update(zip(sorted(set(range(83))-q.keys()),missing,strict=True))
            marks=(0,0,0)
            for c,values in req.items():
                for p,phase,b in values:
                    marks=mark(marks,(p*q[c]+phase)%83,b,a,d)
                    assert marks is not None
            if attempt==0:
                invq={v:c for c,v in q.items()}
                phase=k
                plant=[]
                for t in reversed(range(1,25)):
                    h=rng.choice([z for z in range(83) if marks[0]>>z&1])
                    b=(marks[1]>>h)&1
                    phase=(phase-d*b)*pow(a,-1,83)%83
                    plant.append(invq[(h-phase)*pow(a,1-t,83)%83])
                assert search(plant[::-1],q,a,d,k,marks) is not None
                plants+=1
            for s,seq in enumerate(samples):
                for i,n in enumerate(widths):
                    out=search(seq[-n:],q,a,d,k,marks)
                    if out is None:break
                    wins[s][i]+=1
                    start,state,bits=out
                    name=f'{s}/{n}'
                    if name in witnesses and (s,n)!=(0,24):continue
                    hs={h:(state[1]>>h)&1 for h in range(83) if state[0]>>h&1}
                    assert all((a*h+b*d)%83 not in hs for h,b in hs.items())
                    deck=replay(seq[-n:],q,a,d,start,bits,25-n,hs)
                    assert all(deck[(pow(a,24,83)*z+k)%83]==c for c,z in q.items())
                    for p,branch in [('W1',[int(u!=j or mid) for u in range(4)]),('E1',[int(u==j and mid) for u in range(4)]),('E2',list(map(int,word)))]:
                        replay(ROWS[p][25:25+len(branch)],q,a,d,k,branch,25,hs)
                    key=dict(q=q,heads=hs,bits=bits,phase=start,attempt=attempt)
                    witnesses.setdefault(name,key)
                    if (s,n)==(0,24):all_layout_extensions.append([attempt,extend_all(key,a,d)[-1]])
    key=witnesses.get('0/24')
    frozen={}
    if key:
        for panel,row in ROWS.items():
            phase=key['phase']
            for t in range(1,len(row)):
                h=(pow(a,t-1,83)*key['q'][row[t]]+phase)%83
                if h not in key['heads']:break
                phase=(a*phase+d*key['heads'][h])%83
            else:
                t=len(row)
            frozen[panel]=t
    return dict(all_layout_extensions=all_layout_extensions,frozen_first_unread=frozen,case=[a,D,signs],history=[mid,word,k],wins=wins,witnesses=witnesses,plants=plants,layouts=layouts)


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    jobs=[(i,c,next(r for r in rows if r[4][0][0])) for i,(c,rows) in enumerate(zip(data['cases'],data['records']))]
    with ProcessPoolExecutor(max_workers=10) as pool:out=list(pool.map(run,jobs))
    print([r['wins'] for r in out])
    paths=[CORPUS,PRIOR,Path(__file__),HERE/'stutter_fork_cubes.py',HERE/'stutter_slot_support.py',HERE/'stutter_opening_backward.py',HERE/'stutter_class_histories.py',HERE/'affine_stutter_repeats.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,coords='raw [25-n,25) opening followed by E1/W1 [25,29), E2 [25,34); opening entry phase free',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))



