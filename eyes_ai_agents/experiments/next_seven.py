from next_free import *
V=Path(__file__)
def trial(idx):
    x=src[idx];ev=x['job'][1]
    locked={D[k][i] for k,i in ev if i==min(t for l,t in ev if l==k)}
    actual={k:D[k][t] for k,t in ends.items() if t<len(D[k])}
    def phase(k):return (ends[k],sorted(i for l,i in ev if l==k))
    blocked={k:{D[l][ends[l]-1] for l in ends if phase(k)==phase(l) and [l,ends[l]-1] not in ev} for k in actual}
    rng=random.Random(2180)
    cases=[actual]
    while len(cases)<13:
        mapping=dict(zip(sorted(set(actual.values())),rng.sample(range(83),len(set(actual.values())))))
        ext={k:mapping[c] for k,c in actual.items()}
        if all(c not in blocked[k] for k,c in ext.items()):cases.append(ext)
    order=list(range(13));rng.shuffle(order)
    out={}
    for i in order:
        s,ask=build(idx,set(range(83))-locked)
        assert ask({},True)['status']=='True'
        out[i]=dict(ext=cases[i],**ask(cases[i]))
        print(idx,i,out[i]['status'],flush=True)
        s.delete()
    return [out[i] for i in range(13)]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:rec=list(ex.map(trial,range(3)))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,C,J,V,P.with_name('column_orbit.py'),P.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full, E1 [0,50), others [0,25). Seven next labels simultaneously, actual first then controls.',seed=2180,cap=30000,results=rec))+'\n')
