from fork_insert_fold import *
P=Path(__file__)
def main():
    files=[P,CORPUS,P.with_name('paperclip_three_distances.py'),P.with_name('fork_insert_keys.c')]
    for suffix in ['guard','fold','keys','early','ablate']:
        f=P.with_name('fork_insert_'+suffix+'.json');files.append(f)
        doc=json.loads(f.read_text())
        for fn,z in doc['hashes'].items():
            path=CORPUS if fn==CORPUS.name else P.with_name(fn)
            assert hashlib.sha256(path.read_bytes()).hexdigest()==z
        if suffix=='keys':strong=doc['records']
        if suffix=='early':weak=doc['records']
    e,f,w=data['E4'],data['E5'],data['W4']
    assert e[28]==e[70]==4 and f[30]==f[71]==60
    assert e[73]==e[77]==e[109]==60 and f[74]==f[78]==f[109]==25
    assert w[73]==w[101]==37 and w[76]==w[80]==66
    assert (f[66:99].count(f[71]),w[68:101].count(w[73]))==(1,1)
    pairs=[]
    for group in [west[:33],west[33:]]:
        labels=[(data[k][s],data[l][t]) for (k,s),(l,t) in group]
        pairs.extend(z for z,label in zip(group,labels) if labels.count(label)>1)
    ties=h3+pairs
    assert len(ties)==35
    single=(('E5',71),('W4',73))
    assert single not in ties and single==west[38]
    out=[]
    for idx,record in enumerate([strong[1]]+weak):
        key=record['key'];p=key['perm'];root=key['root'];h=set(key['layout'])
        assert set(root)==set(p)==set(range(83)) and len(h)==37
        assert p.index(0) not in h and not any(i-1 in h for i in h if i)
        heads={}
        for k,t in zip(['E4','W4','E5'],key['times']):
            r=[root.index(i) for i in range(83)]
            for j,c in enumerate(data[k][1:],1):
                a=heads[k,j]=r[c]
                assert a in h and (a==0)==(t==j)
                r=[p.index(v) if not a else (v-1)%83 for v in r]
        assert len(heads)==350 and all(heads[a]==heads[b] for a,b in ties)
        assert (heads[single[0]]==heads[single[1]])==(idx==0)
        dif=[i for i in range(1,112) if (heads['E4',i]==0)!=(heads['E5',i+1]==0)]
        early=[i for i in dif if 29<=i<70];late=[i for i in dif if 78<=i<109]
        assert len(early)==(idx==0) and len(late)==1
        assert key['hash']==hashlib.sha256(json.dumps([root,p]).encode()).hexdigest()
        out.append(dict(hash=key['hash'],used=len(set(heads.values())),diff=dif,early=early,late=late,times=key['times'],singleton=[heads[x] for x in single]))
    rng=random.Random(2123)
    for it in range(100):
        p=rng.sample(range(83),83);q=rng.sample(range(83),83)
        for t in (41,32):
            z=rng.randrange(83);path=[rng.choice([p,q]) for j in range(t)]
            x=z
            for row in path:x=row[x]
            for row in path[::-1]:x=row.index(x)
            assert x==z
    print(out)
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,seed=2123,controls=100,coordinates='raw zero-based header inclusive. raw1 common reset for witnesses. E4 offset i compared E5 i+1. times E4 W4 E5',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
