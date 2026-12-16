from fork_insert_missing_run import *
from rotation_lower import CORPUS
from fork_insert_missing_fold import screen as fold
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def test(t):
    x=t|{'W3':14}
    return fold(data|{'W3':data['W3'][:14]},x,allties+implied)
def controls2():
    rng=random.Random(2120)
    for it in range(25):
        rows={};ts=[24,25,61,26,48,14,6,9,51]
        H=set(range(0,72,2))|{71};R=list(range(83));root=rng.sample(R,83);p=rng.sample(R,83)
        while p.index(0) in H:rng.shuffle(p)
        force={('E4',28):71,('E5',30):70,('E4',109):70,('E5',109):71}
        by=defaultdict(list)
        for k,t in zip(keys,ts):
            z=root;rows[k]=[-1];prev=-1
            for i in range(1,len(data[k])):
                allowed=H-{0}
                if prev==71:allowed.discard(70)
                if force.get((k,i+1))==70:allowed.discard(71)
                h=0 if i==t else force.get((k,i),rng.choice(sorted(allowed)))
                by[h].append((k,i));prev=h
                rows[k].append(z[h]);z=z[1:]+z[:1] if h else [z[a] for a in p]
        ties=[(l[0],x) for l in by.values() for x in l[1:]]
        rng.shuffle(ties);ties=ties[:83]+implied
        assert scan(keys,9,ties,rows,probe=ts)==0
        assert fold(rows,dict(zip(keys,ts)),ties)=='open'
    for k in ('sync','pair'):
        a,b,c=json.loads(P.with_name('fork_insert_'+k+'.json').read_text())['win']['times']
        assert scan([keys[i] for i in [0,1,4,2,3,5,6,7,8]],3,probe=[a,c,0,0,b,0,0,0,0])==0
def main():
    controls();controls2()
    check=P.with_name('fork_insert_missing_fold.json')
    ref=json.loads(check.read_text())
    out,c=scan(keys,5,packing=0)
    assert sorted(tuple(r[:5]) for r in out)==sorted(tuple(t[k] for k in keys[:5]) for t in ref)
    order=keys[:5]+[keys[6],keys[5],keys[7],keys[8]]
    brief,c0=scan(order,6,rows=data|{'W3':data['W3'][:14]})
    assert max(x[6] for x in brief)==13
    with ProcessPoolExecutor(8) as pool:
        why=Counter(pool.map(test,ref,chunksize=20))
    print('independent W3 untriggered through 13',why,flush=True)
    full,c1=scan(order,6)
    assert max(x[6] for x in full)==12
    st,cs=scan(keys[:5]+[keys[8]]+keys[5:8],6,sync=1)
    assert set(r[3] for r in st)=={25,26,27,28,34}
    example,csamp=scan(keys[:5]+[keys[8],keys[6],keys[7],keys[5]],9,sync=1,cap=2000)
    print('nine',example[0])
    files=[P,check,CORPUS,source,P.with_name('fork_insert_missing.c')]+[P.with_name('fork_insert_missing'+s+'.py') for s in ('','_fold','_run','_check')]+[P.with_name('fork_insert_pair.py'),P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py')]
    obj=dict(five=out,plain_counts=c,brief_counts=c0,brief_ref=why,full_counts=c1,dates_w3=sorted(set(x[6] for x in full)),stutter=cs,sample=example[:5],capped9=csamp,seed=2120,controls=25,order=keys,coordinates='raw zero-based header inclusive. raw1 common reset. length sentinel for no trigger',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
    P.with_suffix('.json').write_text(json.dumps(obj))
if __name__=='__main__':main()

