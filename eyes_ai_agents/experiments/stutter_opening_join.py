"""Join a nine-panel opening tree to the fixed raw25 fork phase."""
import hashlib
import json
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stutter_opening_layouts import CORPUS,ROWS,chart,fork,mark,replay

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_opening_layouts.json'


def join(rows,q,a,d,end,initial,stop=10):
    # All possible phases at stop that can reach the fork on the main branch.
    inv=pow(a,-1,83)
    allowed=set()
    def back(t,k,state):
        if t<stop:
            allowed.add(k)
            return
        z=pow(a,t-1,83)*q[rows[0][t]]
        for b in (0,1):
            prev=(k-d*b)*inv%83
            ext=mark(state,(z+prev)%83,b,a,d)
            if ext is not None:back(t-1,prev,ext)
    back(24,end,initial)
    # Merge identical observed prefixes: deterministic inversion from common state.
    index={():0}
    steps=[]
    def add(prefix):
        if prefix not in index:
            index[prefix]=len(index)
            t=len(prefix)
            steps.append((index[prefix[:-1]],pow(a,t-1,83)*q[prefix[-1]]%83))
        return index[prefix]
    for t in range(1,stop):
        for row in rows:add(tuple(row[1:t+1]))
    boundary=len(steps)
    main=add(tuple(rows[0][1:stop]))
    for t in range(stop,25):add(tuple(rows[0][1:t+1]))
    endpoint=index[tuple(rows[0][1:25])]
    phases=[0]*len(index)
    calls=0
    prefix_ok=False
    def visit(i,state):
        nonlocal calls,prefix_ok
        calls+=1
        if calls>200000:return None
        if i==boundary:
            prefix_ok=True
            if phases[main] not in allowed:return False
        if i==len(steps):return state if phases[endpoint]==end else False
        parent,z=steps[i]
        k=phases[parent]
        h=(k+z)%83
        for b in (0,1):
            ext=mark(state,h,b,a,d)
            if ext is None:continue
            phases[i+1]=(a*k+d*b)%83
            outcome=visit(i+1,ext)
            if outcome is not False:return outcome
        return False
    for start in range(83):
        phases[0]=start
        result=visit(0,initial)
        if result is None:return 'UNKNOWN',prefix_ok,calls,None
        if result is not False:
            hs={h:(result[1]>>h)&1 for h in range(83) if result[0]>>h&1}
            for p,row in enumerate(rows):
                k=start
                bits=[]
                seq=row[1:25 if p==0 else stop]
                for t,c in enumerate(seq,1):
                    h=(pow(a,t-1,83)*q[c]+k)%83
                    bits.append(hs[h])
                    k=(a*k+d*hs[h])%83
                replay(seq,q,a,d,start,bits,1,hs)
                assert p!=0 or k==end
            return 'YES',prefix_ok,calls,dict(start=start,heads=hs)
    return 'NO',prefix_ok,calls,None


def run(job):
    idx,rec=job
    a,D,signs=rec['case']
    mid,word,end=rec['history']
    j=2 if a==19 else 1
    d=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    _,req=fork(a,d,j,mid,list(map(int,word)))
    maps,_=chart(ROWS,a,D,signs)
    reserved=set(req)
    for m in maps:reserved.update(m);reserved.update(m.values())
    free=sorted(set(range(83))-reserved)
    q={int(c):z for c,z in rec['witnesses']['0/24']['q'].items()}
    rng=random.Random(173200+idx)
    marks=(0,0,0)
    for c,values in req.items():
        for p,k,b in values:
            marks=mark(marks,(p*q[c]+k)%83,b,a,d)
            assert marks is not None
    rows=list(ROWS.values())
    # Shift all prefix columns jointly. Keep columns with identical panel
    # symbols together, and transmit the same replacement to the main branch.
    ctrl=[row[:1]+row[5:10]+row[1:5]+row[10:] for row in rows]
    plant_key=rec['witnesses']['0/24']
    hs={int(h):b for h,b in plant_key['heads'].items()}
    invq={v:c for c,v in q.items()}
    planted=[rows[0]]
    for row in rows[1:]:
        seq=[0];k=plant_key['phase']
        for t in range(1,10):
            h=rng.choice(list(hs))
            seq.append(invq[(h-k)*pow(a,1-t,83)%83])
            k=(a*k+d*hs[h])%83
        planted.append(seq)
    assert join(planted,q,a,d,end,marks)[0]=='YES'
    out=[]
    for attempt in range(16):
        if attempt:
            vals=[q[c] for c in free]
            rng.shuffle(vals)
            q.update(zip(free,vals))
        tests=[]
        for seq in (rows,ctrl):
            status,prefix,calls,key=join(seq,q,a,d,end,marks)
            if key:
                key['q']=dict(q)
                key['extension']=[]
                for stop in range(11,26):
                    extended=join(seq,q,a,d,end,marks,stop)
                    key['extension'].append([stop,*extended[:3],extended[3]])
                    if extended[0]!='YES':
                        if extended[0]=='NO':
                            prefixes={}
                            for n,row in zip(ROWS,seq):
                                path=tuple(row[1:stop])
                                if path!=tuple(seq[0][1:stop]):
                                    prefixes.setdefault(path,n)
                            keys=list(prefixes)
                            small=[]
                            for mask in sorted(range(1,1<<len(keys)),key=int.bit_count):
                                if any(mask&m==m for m in small):continue
                                subset=[seq[0]]+[list((0,)+s) for i,s in enumerate(keys) if mask>>i&1]
                                result=join(subset,q,a,d,end,marks,stop)[0]
                                assert result!='UNKNOWN'
                                if result=='NO':small.append(mask)
                            key['minimal_other_branches']=[[prefixes[p] for i,p in enumerate(keys) if m>>i&1] for m in small]
                        break
                for p,branch in [('W1',[int(u!=j or mid) for u in range(4)]),('E1',[int(u==j and mid) for u in range(4)]),('E2',list(map(int,word)))]:
                    replay(ROWS[p][25:25+len(branch)],q,a,d,end,branch,25,key['heads'])
            tests.append([status,prefix,calls,key])
        out.append(tests)
    return out


if __name__=='__main__':
    prior=json.loads(PRIOR.read_bytes())
    with ProcessPoolExecutor(max_workers=10) as pool:r=list(pool.map(run,enumerate(prior['records'])))
    print([Counter((pair[s][0],pair[s][1]) for case in r for pair in case) for s in range(2)])
    files=[Path(__file__),CORPUS,PRIOR,HERE/'stutter_opening_layouts.py',HERE/'stutter_opening_backward.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_class_histories.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=r,coords='raw1:10 nine panels then E1 raw10:25 joined to N1731 fork. Displaced control rotates first nine body columns by four.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))



