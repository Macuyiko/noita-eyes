"""Shared-head propagation on all card positions, with arbitrary common reset."""
import hashlib
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]
N=83
ALL=(1<<N)-1


def rot(v,n):
    n%=N
    return ((v<<n)&ALL)|(v>>(N-n))


def touched(mask,d):
    # Positions touched by every candidate swap.
    if mask & (mask-1):
        a=mask&-mask;b=mask-a
        if b & (b-1):return 0
        return (a|rot(a,d)) & (b|rot(b,d))
    return mask|rot(mask,d)


def step(l,r,c,d,s):
    unturned=[rot(v,-s) for v in r]
    h=l[c]&rot(unturned[c],-d)
    for j,(a,b) in enumerate(zip(l,unturned)):
        if j==c:continue
        still=a&b
        # A candidate h loses its stationary witness only if every such
        # witness lies at h or h+D. An alternative is the passive swap.
        forbidden=touched(still,-d) if still else ALL
        h &= (~forbidden)|(rot(a,-d)&b)
        if not h:return False
    if not h:return False
    allowed=~touched(h,d)
    for j,(a,b) in enumerate(zip(l,unturned)):
        if j==c:
            l[j]=h;r[j]=rot(h,d+s)
        else:
            still=a&b&allowed
            passive=rot(a,-d)&b&h
            l[j]=still|rot(passive,d)
            r[j]=rot(still|passive,s)
    return True


def transition_oracle(rng):
    for n in range(250):
        d=rng.randrange(1,N);s=rng.randrange(N);c=rng.randrange(N)
        l=[ALL if rng.randrange(4) else sum(1<<p for p in rng.sample(range(N),rng.randrange(1,6))) for _ in range(N)]
        target=[ALL]*N if n%2 else [rng.getrandbits(N) for _ in range(N)]
        l[c]=sum(1<<p for p in rng.sample(range(N),1+n%8))
        old=[0]*N;new=[0]*N
        for h in range(N):
            if not (l[c]>>h&1):continue
            partner=(h+d)%N
            def swap(mask):
                if (mask>>h ^ mask>>partner)&1:return mask^(1<<h)^(1<<partner)
                return mask
            prev=[a & swap(rot(b,-s)) & ((1<<h) if j==c else ~(1<<h))
                  for j,(a,b) in enumerate(zip(l,target))]
            if all(prev):
                for j,x in enumerate(prev):
                    old[j]|=x;new[j]|=rot(swap(x),s)
        res=step(l,target,c,d,s)
        assert res==bool(old[c]) and (not res or (l==old and target==new))


def branches(rows,k,d,s,v,stop_first=False):
    _,c,mask=min((x.bit_count(),c,x) for c,x in enumerate(next(iter(v.values()))[0]))
    positions=[j for j in range(N) if mask>>j&1]
    results={}
    for j in positions:
        child,why=propagate(rows,k,d,s,initial={c:j})
        results[j]=why
        if child and stop_first:break
    return dict(card=c,positions=positions,results=results)


def propagate(rows,k,d,s,limit=20,initial=None,links=(),fixed=(),shared=True):
    v={p:[[ALL]*N for _ in range(len(row)+1)] for p,row in rows.items()}
    for p,row in rows.items():
        for i,c in enumerate(row):
            v[p][i][c]=(1<<k)-1
    if initial:
        for c,pos in initial.items():
            for states in v.values():states[0][c]&=1<<pos
    for p,i,h in fixed:
        v[p][i][rows[p][i]] &= 1<<h
    for iteration in range(1,limit+1):
        before=sum(x.bit_count() for states in v.values() for state in states for x in state)
        if shared:
            for c in range(N):
                common=ALL
                for states in v.values():common &= states[0][c]
                if not common:return None,(iteration,'root',c)
                for states in v.values():states[0][c]=common
        for p,i,q,j,segment in links:
            pairs=set(zip(rows[p][i:i+segment],rows[q][j:j+segment],strict=True))
            for dt in range(segment+1):
                left,right=v[p][i+dt],v[q][j+dt]
                for a,b in pairs:
                    mask=left[a]&right[b]
                    if not mask:return None,(iteration,'linked',i+dt)
                    left[a]=right[b]=mask
        for p,row in rows.items():
            for ids in (range(len(row)),reversed(range(len(row)))):
                for i in ids:
                    if not step(v[p][i],v[p][i+1],row[i],d,s):return None,(iteration,p,i)
        for states in v.values():
            for state in states:
                used=0
                for a in state:
                    if not a or (not a&(a-1) and a&used):return None,(iteration,'collision',-1)
                    if not a&(a-1):used|=a
                if used:
                    for j,a in enumerate(state):
                        if a&(a-1):state[j]&=~used
        if before==sum(x.bit_count() for states in v.values() for state in states for x in state):break
    return v,(iteration,'survives',0)


def run():
    src=ROOT/'data/corpus.json';physical=Path(__file__).with_name('naugam_three_panel.json')
    data=json.loads(src.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    key=json.loads(physical.read_bytes())['witness']
    k,d,s=[key[x] for x in ('K','D','S')]
    rng=random.Random(1423)
    transition_oracle(rng)
    deck=rng.sample(range(N),N)
    plant={};paths={}
    for p,row in data.items():
        cur=deck.copy();plant[p]=[];paths[p]=[]
        for _ in row:
            h=rng.randrange(k);j=(h+d)%N;paths[p].append(h)
            plant[p].append(cur[h]);cur[h],cur[j]=cur[j],cur[h];cur=cur[-s:]+cur[:-s]
    vp,status=propagate(plant,k,d,s)
    assert vp and all(vp[p][i][c]>>paths[p][i]&1 for p,row in plant.items() for i,c in enumerate(row))
    check_card=min(range(N),key=lambda c:vp['E1'][0][c].bit_count())
    planted_branch,why=propagate(plant,k,d,s,initial={check_card:deck.index(check_card)})
    assert planted_branch and all(planted_branch[p][i][c]>>paths[p][i]&1 for p,row in plant.items() for i,c in enumerate(row))
    out=[]
    for start in (0,1):
        rows={p:r[start:] for p,r in data.items()}
        v,stat=propagate(rows,k,d,s)
        info=dict(status=stat)
        if v:
            heads={p:[v[p][i][c] for i,c in enumerate(row)] for p,row in rows.items()}
            info.update(heads=heads,root_options=sum(x.bit_count() for x in v['E1'][0]))
            info['local_violations']={p:[t+i for i,h in enumerate(word) if not heads[p][t+i-start]>>h&1]
                                      for p,t,word in zip(('E4','E5','W4'),(57,58,59),key['words'])}
            info['branch']=branches(rows,k,d,s,v)
            info['width_scan']={}
            for width in range(k+1,42):
                vw,_=propagate(rows,width,d,s)
                assert vw
                info['width_scan'][width]=branches(rows,width,d,s,vw,True)
        out.append(info)
    return dict(cases=out,plant=status,planted_branch=why,transition_oracles=250,coords='raw0 full, or reset at raw1; no plaintext ties',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,physical,Path(__file__))})


if __name__=='__main__':
    r=run()
    print([(c['status'],c.get('root_options'),c.get('local_violations')) for c in r['cases']])
    Path(__file__).with_suffix('.json').write_text(json.dumps(r))
