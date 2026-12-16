"""Check the CNF against physical full-length random planted wheels."""
import trigger_adjacent as model
from trigger_adjacent import *
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rng=random.Random(2090)
    out=[]
    base=model.Solver
    for gap,maximum in [(2,12),(3,12),(3,150),(2,150)]:
        deck=rng.sample(range(83),83)
        physical=deck[:]
        allowed=[0,1]+rng.sample(list(range(3,82,2)),35)
        sample={}
        for k,row in data.items():
            physical=deck[:]
            sample[k]=[0]
            nxt=rng.randint(1,maximum)
            for i in range(1,len(row)):
                h=rng.choice(allowed[1:]) if i!=nxt else 0
                sample[k].append(physical[h])
                if h==0:nxt+=rng.randint(gap,maximum)
                advance=1+int(h==0)
                physical=physical[advance:]+physical[:advance]
        def pinned(**kw):
            s=base(**kw)
            # IDPool first allocates the label-by-rank table in row major order.
            for pos,c in enumerate(deck):s.add_clause([1+c*83+pos])
            return s
        model.Solver=pinned
        res=solve((sample,[],gap,maximum,10000,False,'cadical195'))
        assert res['ranks']==[deck.index(i) for i in range(83)]
        out.append(dict(gap=gap,maximum=maximum,key=deck,heads=allowed,plant=sha256(json.dumps(sample).encode()).hexdigest(),result=res))
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2090,coordinates='raw zero-based header-inclusive common raw1',controls=out,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('trigger_adjacent.py')]}),indent=1))
if __name__=='__main__':main()
