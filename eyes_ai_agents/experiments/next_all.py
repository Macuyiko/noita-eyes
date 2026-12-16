from next_free import *
V=Path(__file__)
def trial(idx):
    x=src[idx];old=x['key'][0];locked=set()
    for k,i in x['job'][1]:
        if i==min(t for l,t in x['job'][1] if l==k):locked.add(D[k][i])
    s,ask=build(idx,set(old)-locked)
    assert ask({},True)['status']=='True'
    order=list(range(83));random.Random(2179).shuffle(order)
    results={}
    for i,c in enumerate(order):
        results[c]=ask({'W3':c,'E4':c})
        if i%20==19:print(idx,i+1,Counter(x['status'] for x in results.values()),flush=True)
    s.delete()
    return [results[c] for c in range(83)]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:rec=list(ex.map(trial,range(3)))
    for r in rec:print(Counter(x['status'] for x in r),[c for c,x in enumerate(r) if x['status']!='True'])
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,C,J,V)},coordinates='raw zero-based header inclusive W1 E2 full, E1 [0,50), others [0,25). Shared W3 and E4 raw25 probes 0..82 with free root except forced first triggers.',seed=2179,cap=30000,results=rec))+'\n')
