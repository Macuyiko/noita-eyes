from pathlib import Path
import sys,random,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];OLD=ROOT/'experiments/naugam_passage_slots'
sys.path.insert(0,str(OLD))
from all26 import exact
from prepare import NAMES,load_corpus
def inputs(tag,rows):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
if __name__=='__main__':
    data=exact();jobs=[]
    for (d,s),(_,masks) in sorted(data.items()):
        if d>41 or not s:continue
        for p in range(83):
            if masks[0]>>p&1:jobs.append((d,s,p))
    (HERE/'jobs.in').write_text('\n'.join(' '.join(map(str,v)) for v in jobs))
    rows=list(load_corpus().values());inputs('eyes',rows)
    rng=random.Random(1033);d,s=19,8
    initial=list(range(83));rng.shuffle(initial)
    words=[[rng.randrange(26) for _ in r] for r in rows];ct=[]
    for w in words:
        deck=initial.copy();row=[]
        for h in w:
            row.append(deck[h]);j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]
        ct.append(row)
    inputs('plant',ct);(HERE/'plant.job').write_text(f'{d} {s} {initial.index(77)}')
    (HERE/'plant.json').write_text(json.dumps(dict(key=initial,d=d,s=s,words=words)))
