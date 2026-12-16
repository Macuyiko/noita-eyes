from phrase_boundary import *
def repair():
    for s in masks():
        yield s[:68]+'0?'+s[70:]
def grow(a,ix):
    for s in a:
        if s[ix]!='?':
            yield s;continue
        yield s[:ix]+'0'+s[ix+1:]
        if s[ix-1]!='1'and s[ix+1]!='1':
            yield s[:ix]+'1'+s[ix+1:]
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def controls():
    r=random.Random(2227);out=[]
    for group in (list(masks()),list(repair())):
        for pattern in r.sample(group,24):
            ms=[pattern]
            for i in range(87):ms=[r.choice(list(grow(ms,i)))] if 0<i<86 else ms
            m=ms[0].replace('?','0')
            assert all('11' not in ''.join(m[i]for i in w)for w in W.values())
            root=r.sample(range(83),83)
            heads=[0 if c=='1'else r.randrange(1,37)*2 for c in m]
            while True:
                B=r.sample(range(83),83)
                if B[0]not in heads:break
            data={}
            for k,w in W.items():
                state=root[:];data[k]=[0]
                for h in w:
                    data[k].append(state[heads[h]])
                    if m[h]=='1':
                        v=state[:]
                        for i,j in enumerate(B):v[j]=state[i]
                        state=v
                    else:state=state[-1:]+state[:-1]
            t=Test(data)
            assert t.check([pattern,m])==[pattern,m]
            t.close()
            out.append(digest([root,heads,B,m]))
    return out
def run():
    t=Test(D)
    base=list(masks())
    assert len(set(base))==408 and not t.check(base)
    a=t.check(list(repair()))
    counts=[len(a)]
    for i in [*range(39,57),60,61,62]:
        b=list(grow(a,i));a=[]
        for j in range(0,len(b),16000):a.extend(t.check(b[j:j+16000]))
        print(i,len(b),len(a),flush=True)
        counts.append([i,len(b),len(a)])
    t.close()
    assert len(a)==len(set(a))
    fixed={i:a[0][i] for i in range(87)if len({s[i]for s in a})==1}
    hist=collections.Counter(tuple(sum(m[x]=='1'for x in w[23:]) for w in W.values())for m in a)
    print(fixed,sorted(hist)[:3])
    f=Path(__file__)
    files=[f,C,F,F.with_suffix('.cpp'),F.with_name('phrase_fold.py')]
    f.with_suffix('.json').write_text(json.dumps(dict(coordinates='raw zero-based [24,end) W1,E2,E1. template IDs 0..86',fixed=fixed,counts=counts,digest=digest(a),histogram=sorted(hist.items()),controls=controls(),files={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files})))
if __name__=='__main__':run()
