import joint_loop as J
from joint_loop import *
Q=Path(__file__)
def test(job):
    mode,s,i=job
    J.edges=[] if mode=='free' else [(u,v) for u,v in edges if all(D[k][t] in (40,21,26,67) for k,t in (u,v))]
    assert len(J.edges)==(0 if mode=='free' else 9)
    r=trial((s,i,'target',50000))
    r['mode']=mode
    return r
if __name__=='__main__':
    files=[P.with_name('joint_'+name+'.json') for name in ['all','hard','loop','local']]
    results={}
    for f in files[:2]:
        for x in json.loads(f.read_bytes())['results']:
            if len(x['job'])==4:results[tuple(x['job'][:2])]=x['status']
    assert len(results)==6474
    print(Counter((s,v) for (s,i),v in results.items()),flush=True)
    jobs=[(m,s,i) for m in ['free','nine'] for (s,i),v in results.items() if v=='False']
    out=dict(hashes={x.name:sha(x.read_bytes()) for x in [P,Q,C,L,*files]},coordinates='raw zero-based header inclusive [start,end), all nine. Job=start,index into four_card_loop.json,kind,cap. Mode free or nine ties.',results=[])
    with ProcessPoolExecutor(8) as ex:
        for i,r in enumerate(ex.map(test,jobs)):
            out['results'].append(r)
    print(Counter((x['mode'],x['job'][0],x['status']) for x in out['results']))
    Q.with_suffix('.json').write_text(json.dumps(out)+'\n')
