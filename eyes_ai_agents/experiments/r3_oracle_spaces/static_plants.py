from run import HERE,load_corpus
import random,json
jobs=[tuple(map(int,l.split())) for l in (HERE/'eyes.jobs').read_text().splitlines()]
first={}
for j in jobs:
    if j[2]>=37:first.setdefault(j[0],j)
rng=random.Random(106202)
for i,s,k,*G in first.values():
    key=rng.sample(range(83),83)
    spaces=set(rng.sample(range(83),18))
    words=[];ct=[]
    for target in load_corpus().values():
        deck=key[:];w=[];r=[]
        for _ in target[1:]:
            choices=[h for h in range(k) if (h==0)==(deck[h] in spaces)]
            h=rng.choice(choices)
            w.append(h);r.append(deck[h]);deck=[deck[u] for u in (G if h==0 else [(x+s)%83 for x in range(83)])]
        words.append(w);ct.append(r)
    tag=f'static{i}'
    (HERE/(tag+'.jobs')).write_text(' '.join(map(str,[i,s,k,*G]))+'\n')
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in ct))
    (HERE/(tag+'.json')).write_text(json.dumps(dict(key=key,spaces=sorted(spaces),words=words)))
