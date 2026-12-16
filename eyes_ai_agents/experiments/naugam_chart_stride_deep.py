import json, random
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from naugam_chart_stride_last import check
from naugam_chart_root_branch import pick,positions
from naugam_chart_shared_prefix import plant

def probe(args):
    rows,heads,pins=args
    root=check(rows,heads,pins)
    if root is None:return [],None
    if all(v.bit_count()==1 for v in root):
        deck=[0]*83
        for c,v in enumerate(root):deck[v.bit_length()-1]=c
        for row in rows:
            a=deck.copy()
            for c in row:
                h=a.index(c)
                if not heads>>h&1:return [],None
                j=(h+30)%83;a[h],a[j]=a[j],a[h];a=a[-11:]+a[:-11]
        return [],deck
    c,m=pick(root)
    return [{**pins,c:h} for h in positions(m)],None

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_stride_last.json',here/'naugam_chart_stride_last.py',here/'naugam_chart_root_branch.py',here/'naugam_chart_shared_prefix.py',Path(__file__)]
    rows=[w[1:] for w in json.loads(files[0].read_bytes())['full'].values()]
    slots=[i*36%83 for i in range(27)];heads=sum(1<<p for p in slots)
    result=json.loads(files[1].read_bytes())['results'][0]
    queue=[{result['card']:int(h)} for h,v in result['branches'].items() if v is not None]
    key=random.Random(20237).sample(range(83),83)
    ctrl=plant(rows,slots,30,11,random.Random(20237));pins={}
    for _ in range(6):
        choices,deck=probe((ctrl,heads,pins))
        if deck:
            assert deck==key
            break
        pins=next(p for p in choices if all(key[h]==c for c,h in p.items()))
    counts=[];witness=None
    with ProcessPoolExecutor(max_workers=12) as pool:
        while queue and len(queue)<=600 and len(counts)<6:
            counts.append(len(queue))
            nxt=[]
            for children,deck in pool.map(probe,[(rows,heads,p) for p in queue]):
                nxt.extend(children)
                if deck:witness=deck;break
            if witness:break
            queue=nxt
            print(counts,len(queue),flush=True)
    status='replayed' if witness else 'open' if queue else 'excluded'
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=[dict(stride=36,start=1,status=status,counts=counts,remaining=len(queue),witness=witness)],coords='Nine raw[1:end) panels; complete root-variable branching from every surviving last-pass position, at most six levels or 600 nodes/frontier; physically replay lone roots. Previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
