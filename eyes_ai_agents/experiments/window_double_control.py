from window_root_recovery import *
rng=random.Random(145899)
results=[]
for small in (0,1):
    root=rng.sample(range(83),83)
    while True:
        geom=rng.sample(range(83),4)
        swap=dict(zip(geom,[geom[1],geom[0],geom[3],geom[2]]))
        bad=[s for s in heads if (s>=50)==small and (swap.get(s,s)+25)%83 in heads]
        if bad:break
    s=bad[0]
    plain=[[s,(swap[s]+25)%83]+rng.choices(heads,k=len(r)-2) for r in rows.values()]
    ctrows=[process(root,geom,small,r,False) for r in plain]
    assert all(r[0]==r[1] for r in ctrows)
    train=ctrows[:-1]+[[]]
    dll.init((ct.c_int*1440)(*(x for row in train for x in row+[-1]*(160-len(row)))))
    out=(ct.c_int*83)();stats=(ct.c_int*2)()
    status=dll.recover((ct.c_int*9)(*map(len,train)),*[s*pow(25,-1,83)%83 for s in geom],small,60,out,stats)
    assert status==1
    deck=[-1]*83
    for x,s in enumerate(out):deck[s*25%83]=x
    assert all(process(deck,geom,small,process(deck,geom,small,r,True),False)==r for r in train)
    hold=process(deck,geom,small,ctrows[-1],True)
    results.append(dict(small=small,key=hashlib.sha256(bytes(root+geom+[small])).hexdigest(),
        correct=sum(a==b for a,b in zip(plain[-1],hold)),decoded=len(hold),reserve=len(plain[-1])))
print(results)
(here/"window_double_control.json").write_text(json.dumps(dict(results=results,hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())))
