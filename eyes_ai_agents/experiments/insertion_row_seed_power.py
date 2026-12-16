import json
from hashlib import sha256
from pathlib import Path
from pair_seed_calendar import rng,shuffled
from insertion_row_information import cycles
from insertion_row_marked_information import witness


if __name__=='__main__':
    prior=Path('experiments/insertion_row_information.json')
    data=json.loads(prior.read_bytes())
    pre=[data['pre'][str(i)] for i in range(83)]
    rare=[];hist={}
    for seed in [*range(65536),1792547164]:
        stream=rng(seed)
        for index in range(2):
            row=shuffled(83,stream)
            c=len(cycles(row));hist[c]=hist.get(c,0)+1
            # At least 81 places remain after reserving the marked slot
            # and its predecessor. Need 51 for three triples and 21 doubles.
            # Greedy next-fit wastes <=2 cells at each exhausted segment.
            if c>16:
                heads=[h for h in range(83) if witness(row,h,pre,data['paths']) is None]
                rare.append(dict(seed=seed,index=index,failed_heads=heads))
    out=dict(histogram=hist,rare=rare,seeds=65537,rows=sum(hist.values()),scope='First two consecutive glibc descending Fisher-Yates rows on 83 positions for seeds0..65535 and 1792547164. Necessary single inserted-row feasibility for every marked read slot, unrestricted entry deck. Other generators and full trajectories untested.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (prior,Path(__file__),Path(__file__).with_name('pair_seed_calendar.py'),Path(__file__).with_name('insertion_row_marked_information.py'))})
    print(out['rows'],max(hist),len(rare),sum(len(x['failed_heads']) for x in rare))
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
