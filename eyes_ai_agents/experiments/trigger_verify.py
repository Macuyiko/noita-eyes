from trigger_reachable_proof import *
def run(case):
    gap,extra,cap,certify=case
    data=json.loads(CORPUS.read_bytes())['full']
    e=sum(ties(data).values(),[])
    res=solve((data,e,gap,12,cap,extra,'cadical195'),certify)
    p=Path(__file__)
    files=[p,CORPUS,p.with_name('trigger_reachable_proof.py'),p.with_name('trigger_reachable.json')]
    p.with_name(f'trigger_verify_{gap}_{int(extra)}.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive common raw1',result=res,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:
        for fut in [ex.submit(run,x) for x in [(3,True,300000,True),(3,False,400000,True),(2,True,1250000,False)]]:fut.result()
