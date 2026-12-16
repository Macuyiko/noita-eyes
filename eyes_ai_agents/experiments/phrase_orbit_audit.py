from phrase_orbit import *
def deckcheck(m,s,l,r,h,d,limit=56):
    # Each row represents the original slot currently occupying each position.
    reads=[]
    for k,w in W.items():
        a=list(range(83))
        for t in range(24,limit+1+5*(k=='E2')):
            token=w[t-1];b=m[token]=='1'
            reads.append((t-5*(k=='E2'),k,d[k][t],0 if b else token,a))
            if b:a=a[l:l+r]+a[:l]+a[l+r:]
            a=a[-s:]+a[:-s]
    def check(end,omit=(),pin=None,full=False):
        loc={};used=set();heads={0:h};on={h}
        off={(h+s+(r if h<l else -l if h<l+r else 0))%83}
        if pin is not None:
            i,x=pin
            if x==h:return False
            heads[i]=x;on.add(x);off.add((x+s)%83)
            if on&off:return False
        pending=[v for v in reads if v[0]<=end and not (v[0]==56 and v[1]in omit)]
        while pending:
            more=[]
            for _,k,c,j,row in pending:
                if j in heads:
                    x=row[heads[j]]
                    if c in loc:
                        if loc[c]!=x:return False
                    elif x in used:return False
                    else:used.add(x);loc[c]=x
                elif c in loc:
                    x=row.index(loc[c])
                    if x==h:return False
                    heads[j]=x;on.add(x);off.add((x+s)%83)
                    if on&off:return False
                else:more.append((_,k,c,j,row))
            if len(more)==len(pending):break
            pending=more
        if full:
            for j in sorted({v[3]for v in pending}):
                if not any(check(end,omit,(j,x)) for x in range(83)):return False
        return True
    return check
def plants():
    rng=random.Random(2229)
    a=data()
    seq=[];keys=[]
    for m in rng.sample(a,128):
        while True:
            s=rng.randrange(1,83);l,r=sorted(rng.sample(range(1,84),2));r-=l;h=rng.randrange(83)
            y=(h+s+(r if h<l else -l if h<l+r else 0))%83
            if y==h:continue
            state=list(range(83))
            for z in W['E2'][60:72]:
                if m[z]=='1':state=state[l:l+r]+state[:l]+state[l+r:]
                state=state[-s:]+state[:-s]
            if state[h]==h:break
        on=[h];off={y}
        for i in rng.sample(range(83),83):
            if i not in off and i!=h and (i+s)%83 not in on:
                on.append(i);off.add((i+s)%83)
        heads=[h if v=='1'else rng.choice(on[1:]) for v in m]
        start=rng.sample(range(83),83);d={}
        for k,w in W.items():
            state=start[:];d[k]=[0]*24
            for z in w[23:]:
                d[k].append(state[heads[z]])
                if heads[z]==h:state=state[l:l+r]+state[:l]+state[l+r:]
                state=state[-s:]+state[:-s]
        assert d['E2'][61]==d['E2'][73] and deckcheck(m,s,l,r,h,d)(56)
        keys.append(digest([s,l,r,h,heads,start]))
        for i in (31,36,41,45,48,50,53,56):
            seq.append(f'{s} {l} {r} {h} {m} '+case(m,i,d))
    result=subprocess.check_output(['tmp/phrase_orbit_control.exe'],input=(str(len(seq))+'\n'+'\n'.join(seq)).encode()).splitlines()
    assert result==[b'11']*len(seq)
    return keys
if __name__=='__main__':
    keys=plants()
    print('plants',len(keys),flush=True)
    sm=Path('tmp/orbit_mask53.txt').read_text().splitlines()
    lg=Path('tmp/orbit_mask56.txt').read_text().splitlines()
    which={v:i for i,v in enumerate(sm)}
    assert all(len(m)==87 for m in lg)
    group=collections.defaultdict(list)
    for m in lg:
        v=''.join(x if z!='?'else '?' for x,z in zip(m,sm[0]))
        group[which[v]].append(m)
    freq=collections.Counter();drop=collections.Counter();cert=0
    for line in Path('tmp/orbit_result53.txt').read_text().splitlines():
        s,l,r,h,k=map(int,line.split())
        for m in group[k]:
            test=deckcheck(m,s,l,r,h,D)
            assert test(53)
            miss=next((end for end in (54,55,56) if not test(end)),57)
            freq[miss]+=1
            if miss>=56:
                for name in W:
                    if test(56,[name]):drop[name]+=1
            if miss==57:
                assert not test(56,full=True)
                cert+=1
    print(freq,drop,cert,flush=True)
    f=Path(__file__)
    files=[C]+[f.with_name('phrase_'+name) for name in ('orbit.cpp orbit.py orbit_extend.cpp orbit_extend.py orbit_control.cpp orbit_audit.py boundary_run.json fold.py letter.py').split()]
    files+=[Path('tmp/phrase_letter.txt')]+[Path(f'tmp/orbit_result{i}.txt')for i in [41,45,48,50,53,56]]
    f.with_suffix('.json').write_text(json.dumps(dict(keys=keys,omit_one=drop,additional_rejected=cert,direct_first_failure=freq,coordinates='raw [24,end] inclusive, E2 five further, plus E2 61..73 loop',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in files})))
