from pathlib import Path
import sys,random,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def save(tag,rows):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
rows=[r[1:] for r in load_corpus().values()];save('eyes',rows)
rng=random.Random(1056)
for s,k in ((44,39),(45,38),(47,36)):
    key=rng.sample(range(83),83);words=[];ct=[]
    for row in rows:
        w=[rng.randrange(k) for x in row];words.append(w)
        p=key[:];r=[]
        for h in w:
            r.append(p[h]);p=p[s:]+p[:s]
            if h==0:p[:27]=p[:27][::-1]
        ct.append(r)
    save(f'plant{s}',ct)
    (HERE/f'plant{s}.json').write_text(json.dumps(dict(key=key,words=words)))
