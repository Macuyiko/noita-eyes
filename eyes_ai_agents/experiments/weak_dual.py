import weak_mask_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__)
def run(ev):
    a,b=ev
    x=F.src[0];old=deepcopy(x)
    try:
        x['job'][1]=[['W1',a],['W1',b]]
        deck=x['key'][0];c=D['W1'][a];j=deck.index(c)
        deck[j],deck[a]=deck[a],deck[j]
        s,ask=F.build(0,set(range(83))-{c})
        base=ask({},cap=30000)
        res=dict(events=ev,base=base)
        if base['status']=='True':
            for k,t in F.masks_pos.items():
                order=list(range(83));random.Random(2187).shuffle(order)
                q={i:ask({k:i},cap=10000) for i in order}
                res[k]=[q[i] for i in range(83)]
                print(ev,k,Counter(z['status'] for z in res[k]),res[k][D[k][t]]['status'],flush=True)
        else:print(ev,base['status'],flush=True)
        s.delete()
        return res
    finally:F.src[0]=old
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:res=list(ex.map(run,itertools.product([25,26,27],[60,61])))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 raw0 full, W1[99] E2[112] masked, ordinary. Retain 47 links and all 25 columns. Separate probes while other stays masked.',seed=2187,results=res))+'\n')
