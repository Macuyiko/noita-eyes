from limits import *
def main():
    key=json.loads(KEY.read_bytes());rows=json.loads(CORPUS.read_bytes())['full']
    z=key['recipe'];known=bound(key['panels']['E2']['word'],rows['E2'],z)
    deck=[-1]*83
    for c,v in known.items():deck[v]=c
    def act(d,u,back):
        r=d.copy()
        if u>=0:
            h,t,s=2*u+1,2*u+2,z[u]
            if back:h,t=t,h
            r[h],r[t],r[s]=d[s],d[h],d[t]
        return r
    tests=[];meta=[]
    for u in range(-1,41):
        master=act(deck,u,True)
        assert act(master,u,False)==deck
        for v in range(-1,41):
            entry=act(master,v,False)
            for p,ct in rows.items():
                if p=='E2':continue
                idx=len(tests);meta.append((u,v,p))
                tests.append(' '.join(map(str,[idx,100,32,*z,*entry,*ct[:32]])))
    # Positive controls have independent one-move preludes from one master and new words.
    rng=random.Random(1004)
    for j in range(24):
        u,v=rng.randrange(41),rng.randrange(41)
        concrete=act(act(key['panels']['E2']['deck'],u,True),v,False)
        partial=act(act(deck,u,True),v,False)
        word=rng.choices(range(41),k=22);ct=[]
        for code in word:
            ct.append(concrete[2*code+1]);concrete=act(concrete,code,False)
        idx=len(tests);meta.append((u,v,'plant'))
        tests.append(' '.join(map(str,[idx,100,len(ct),*z,*partial,*ct])))
    out=batch(tests)
    stats=defaultdict(Counter)
    for idx,ok,stop,nodes in out:
        u,v,p=meta[idx];stats[p]['cases']+=1;stats[p]['SAT']+=ok;stats[p]['UNKNOWN']+=stop;stats[p]['nodes']+=nodes
    assert len(out)==len(meta);print(dict(stats))
    (HERE/'prelude.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':main()
