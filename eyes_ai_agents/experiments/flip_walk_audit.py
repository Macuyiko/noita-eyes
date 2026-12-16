import flip_reverse as rev,flip_medium as mid,flip_prefix as pre
import flip_guard as g,flip_walk as f,flip_axis as a
from flip_walk import *
def verify(rows,ev):
    positives={};negatives={};bylabel=Counter()
    for k,row in rows.items():
        events=ev[k]
        for j,t in enumerate(events):
            if j:pos+=(-1)**j*(t-events[j-1]-1)
            else:pos=t
            (negatives if j%2 else positives)[pos%83]=row[t]
    axes=[]
    for axis in range(83):
        combined=list(positives.items())+[((r+axis)%83,c) for r,c in negatives.items()]
        if len(set(combined))==len(dict(combined))==len(set(c for r,c in combined)):axes.append(axis)
    return dict(positive=len(positives),negative=len(negatives),axes=axes)
def main():
    rng=random.Random(2105);res=[]
    for gap,width in ((2,12),(3,12),(2,5),(3,7)):
        axis=rng.choice(range(3,80,2))
        heads=[0]+rng.sample(list(range(2,81,2)),36)
        deck=rng.sample(range(83),83)
        assert all(((axis-h if h==0 else h-1)%83) not in heads for h in heads)
        rows={};ev={};edges={};prev={}
        for k,row in data.items():
            z=deck[:];rows[k]=[];ev[k]=[]
            nxt=rng.randrange(width)
            for i,c in enumerate(row):
                h=0 if i==nxt else rng.choice(heads[1:])
                if h==0:ev[k].append(i);nxt+=rng.randint(gap,width)
                if h in prev:edges[len(edges)]=prev[h],(k,i)
                prev[h]=(k,i)
                rows[k].append(z[h])
                z=z[1:]+z[:1] if h else [z[(axis-u)%83] for u in range(83)]
        audit(rows,ev,gap,width,edges)
        assert axis in verify(rows,ev)['axes']
        checks=[]
        for module in ((f,g,a,rev) if width==12 else (rev,)):
            x=module.solve(rows,gap,width,edges,5000,ev)
            assert x['answer'],x
            checks.append(x['stats'])
        res.append(dict(seed=2105,axis=axis,heads=heads,deck=deck,stats=checks,plant_hash=sha256(json.dumps(rows).encode()).hexdigest()))
    files=[f.P,g.P,a.P,rev.P,mid.P,pre.P,CORPUS,Path(__file__)]
    checks={}
    for file in f.P.parent.glob('flip_*_*_*_*.json'):
        if not file.name.startswith(('flip_walk_','flip_guard_','flip_axis_','flip_reverse_','flip_prefix_','flip_medium_')):continue
        files.append(file);result=json.loads(file.read_bytes())['results']['solver']
        if result['answer']:checks[file.name]=verify(data,result['events'])
        else:checks[file.name]=result['answer']
    print(checks)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(plants=res,checks=checks,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
