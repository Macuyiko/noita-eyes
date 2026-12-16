from step_three import *
import step_three,step_fast,step_focus
Q=Path(__file__)
def plant(perm,start,rng):
    # Force different header updates. Deliberately hit a renamed card while
    # the ciphertext prefixes still agree, and require opposite tags there.
    a,b=perm
    g=[x for x in range(83) if a[x]!=b[x]]
    root=rng.sample(range(83),83)
    for attempt in range(5000):
        K=set(rng.sample(range(83),42))
        H=set()
        for x in rng.sample(range(83),83):
            dest=perm[x in K][x]
            if x!=dest and dest not in H and all(perm[y in K][y]!=x for y in H):H.add(x)
        if not (H&set(g)):continue
        heads=rng.sample(sorted(H),len(D))
        if not K.intersection(heads) or not set(heads)-K:continue
        states=[]
        for h in heads:
            state=root[:]
            for i,j in enumerate(perm[h in K]):state[j]=root[i]
            states.append(state)
        common=[]
        for t in range(1,21):
            use=[c for c in root if all(state.index(c) in H for state in states)]
            split=[c for c in use if len({s.index(c) in K for s in states})==2]
            if split:break
            same=[c for c in use if len({s.index(c) for s in states})==1]
            c=rng.choice(same)
            common.append(c)
            for s in states:
                h=s.index(c);old=s[:]
                for i,j in enumerate(perm[h in K]):s[j]=old[i]
        if split:break
    assert split
    common.append(split[0])
    H=sorted(H);K=sorted(K)
    heads_by_cell={(k,i):rng.choice(H)for k,row in D.items()for i in range(len(row))}
    for group in components(eq):
        for u in group:heads_by_cell[u]=heads_by_cell[group[0]]
    rows={}
    for k,hdr in zip(D,heads):
        state=root[:];out=rows[k]=[]
        for t in range(len(D[k])):
            if not t:h=hdr
            elif t<=len(common):h=state.index(common[t-1])
            else:h=heads_by_cell[k,t]
            out.append(state[h]);old=state[:]
            for i,j in enumerate(perm[h in K]):state[j]=old[i]
    key=root,H,K
    replay(rows,key,perm,0)
    return rows,key
def stress(job):
    m,d,sign=job
    mod=[step_three,step_fast,step_focus][m]
    mod.planted=plant
    try:return mod.run((d,sign,0,True,5000))
    finally:mod.planted=planted
if __name__=='__main__':
    files=[source,Q,Z,B,step_fast.B,step_focus.B,B.with_name('fresh_clock.py')]
    if len(sys.argv)==1:
        with ProcessPoolExecutor(4) as pool:
            rows=list(pool.map(stress,product(range(3),[1,2,7,21,28,41],[-1,1])))
        assert [x['digest'] for x in rows[:12]]==[x['digest'] for x in rows[12:24]]==[x['digest'] for x in rows[24:]]
        Q.with_name('step_audit_ctrl.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='synthetic raw0, forced header divergence',results=rows))+'\n')
    else:
        results={};controls=0;unknown=0
        targets=[Q.with_name(n+'.json')for n in ['step_three','step_fast_check','step_fast_sweep','step_audit_ctrl']]+sorted(Q.parent.glob('step_focus_*.json'))
        for p in targets:
            data=json.loads(p.read_bytes())
            for f,h in data['hashes'].items():
                assert any(x.name==f and sha(x.read_bytes())==h for x in files),f
            for r in data['results']:
                d,sign,start,ctrl,cap=r['job']
                if ctrl:
                    assert r['status']=='True';controls+=1
                elif r['status']=='False':results[d,sign,start]=p.name
                else:
                    assert r['status']=='None'
                    unknown+=1
        gaps=sorted(set(product(range(1,42),[-1,1],range(2)))-results.keys())
        print(controls,len(results),unknown,gaps)
        if not gaps:Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files+targets},coordinates='all nine raw0/1 full to end, 60 weak ties, guard',controls=controls,caps=unknown,cases=sorted([*k,v] for k,v in results.items())))+'\n')
