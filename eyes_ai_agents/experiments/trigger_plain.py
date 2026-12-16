from trigger_adjacent import *
def run(case):
    gap,maximum,cap,proof=case
    data=json.loads(CORPUS.read_bytes())['full']
    res=solve((data,[],gap,maximum,cap,False,'cadical195'),proof)
    p=Path(__file__)
    files=[p,CORPUS,p.with_name('trigger_adjacent.py'),p.with_name('trigger_adjacent_0.json')]
    p.with_name(f'trigger_plain_{gap}_{maximum}.json').write_text(json.dumps(dict(coordinates='raw zero-based header-inclusive common raw1',ties=0,result=res,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:
        for fut in [ex.submit(run,x) for x in [(3,12,100000,True),(2,12,450000,True),(3,150,300000,True)]]:fut.result()
