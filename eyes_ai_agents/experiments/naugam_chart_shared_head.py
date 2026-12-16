"""Require a common head choice for all 83 position domains at each observed read."""
import json,random
from pathlib import Path
from hashlib import sha256
from naugam_full_domains import ALL,step
from naugam_chart_common_root import domains,matching

def check(rows,heads,d,s,shared,limit=12):
    states=[[[ALL]*83 for _ in range(len(row)+1)] for row in rows]
    for row,st in zip(rows,states):
        for i,c in enumerate(row):st[i][c]=heads
    for it in range(limit):
        before=sum(x.bit_count() for st in states for v in st for x in v)
        if shared:
            root=states[0][0].copy()
            for st in states[1:]:
                root=[p&q for p,q in zip(root,st[0])]
            if not matching([root])[0]:return False,('root',it)
            for st in states:st[0]=root.copy()
        for j,(row,st) in enumerate(zip(rows,states)):
            for sweep in (range(len(row)),reversed(range(len(row)))):
                for i in sweep:
                    if not step(st[i],st[i+1],row[i],d,s):
                        return False,(j,i,it)
        after=sum(x.bit_count() for st in states for v in st for x in v)
        if after==before:break
    return True,(it+1,)

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_gap_check.json',here/'naugam_full_domains.py',here/'naugam_chart_common_root.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    out=[]
    for spec in json.loads(files[1].read_bytes())['results']:
        d,s,symbols=spec['d'],spec['s'],spec['heads']
        heads=sum(1<<int(i) for i in symbols)
        rng=random.Random(20221)
        deck=rng.sample(range(83),83)
        plant=[]
        for row in panels.values():
            a=deck.copy();w=[]
            for _ in row:
                h=rng.choice(symbols);w.append(a[h]);j=(h+d)%83
                a[h],a[j]=a[j],a[h];a=a[-s:]+a[:-s]
            plant.append(w)
        assert check(plant,heads,d,s,True)[0]
        for start in (0,1):
            rows=[w[start:] for w in panels.values()]
            shared=check(rows,heads,d,s,True)
            private=check(rows,heads,d,s,False)
            r=dict(d=d,s=s,chart=spec['chart'],start=start,shared=shared,private=private)
            out.append(r)
            print(d,s,spec['chart'],start,shared,private,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Nine raw[start:end) panels, same arbitrary initial permutation vs free private permutations, free inputs from fixed heads. Whole target previously exposed; survivors only pass necessary test.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
