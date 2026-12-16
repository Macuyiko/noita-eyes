"""Sample fixed readable layouts before fitting any plaintext or initial deck."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json, random
from naugam_chart_shared_prefix import check,plant
def evaluate(args):
    trial,code,h,panels=args
    d,s,start=code
    rows=[w[start:start+40] for w in panels]
    heads=sum(1<<p for p in h)
    if trial<4:
        assert check(plant(rows,h,d,s,random.Random(20229+trial)),heads,d,s,limit=6)
    return trial,code,check(rows,heads,d,s,limit=6)
def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_chart_shared_prefix.py',here/'naugam_chart_common_root.py',here/'naugam_full_domains.py',Path(__file__)]
    panels=list(json.loads(files[0].read_bytes())['full'].values())
    rng=random.Random(202212)
    charts=[sorted(rng.sample(range(41),27)) for _ in range(128)]
    codes=[(d,s,b) for d,s in ((33,8),(30,11)) for b in (0,1)]
    survivors={str(c):[] for c in codes}
    todo=[(i,c,h,panels) for i,h in enumerate(charts) for c in codes]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for i,c,ok in pool.map(evaluate,todo,chunksize=2):
            if ok:survivors[str(c)].append(i)
    print({k:len(v) for k,v in survivors.items()})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(survivors=survivors,charts=charts,seed=202212,coords='All nine raw[start:start+40), six full forward/backward sweeps; same 128 uniform 27-of-41 sets for each condition; four independent planted common decks per condition using actual trie shape. Fit budget zero. Full corpus previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
if __name__=='__main__':main()
