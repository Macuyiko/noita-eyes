from once_rank import *
from once_palette import palette
from once_cost import plant
from once_bound import bound
from once_early import trial
from once_trade import options,fit
from concurrent.futures import ProcessPoolExecutor
B=Path(__file__)
def test(i):
    data,m,pins,_=plant(i)
    p=palette(data)
    marked=sum(len(set(row)&(set(pins[k][1])|set(row[pins[k][0]:pins[k][0]+1]))) for k,row in data.items())
    assert bound(data)['cost']<=p['cost']<=marked
    return [i,p['cost'],marked,sha(json.dumps((data,m,pins)).encode())]
if __name__=='__main__':
    root=B.parent
    w=json.loads((root/'weak_gap.json').read_bytes())['results']
    with ProcessPoolExecutor(8) as pool:
        rec=list(pool.map(test,range(30)))
        controls=list(pool.map(trial,[(a,b,False,10000) for x in w if 'key'in x for a,b in [x['ab']]]))
    print(Counter(x['status'] for x in controls),[x[1] for x in rec])
    assert all(x['status']=='True' for x in controls)
    p=fit(D)
    assert sum(len(p[c][2] if c in p else g[None,()]) for c,g in enumerate(options(D)))==60
    assert bound(D)['cost']==60 and palette(D)['cost']==69
    early=json.loads((root/'once_early.json').read_bytes())['results']
    assert len(early)==1409 and sorted([x['a'],x['b']] for x in early)==sorted([a,b] for a,b in json.loads(Z.with_suffix('.json').read_bytes())['results'] if a<=42 or b<=50)
    files=[B,C,Z,Z.with_name('fresh_clock.py'),root/'weak_gap.json',root/'once_trade.py',Z.with_suffix('.json')]+[root/f'once_{n}.{e}' for n in ('bound','cost','palette','early') for e in ('py','json')]
    B.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all raw0 full, trials use W1 E2 only',controls=controls,plant=rec,maxsat=p))+'\n')

