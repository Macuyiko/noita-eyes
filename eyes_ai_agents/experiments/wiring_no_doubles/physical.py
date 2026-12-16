from pathlib import Path
import sys,itertools,json,random,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=HERE.parent/'eyes_bit_wiring'
sys.path.insert(0,str(OLD))
from fit import action,inverse,getmaps,specs
def setup():
    a,b,chart=[list(map(int,line.split())) for line in (HERE/'witness61').read_text().splitlines()]
    group=[tuple(range(8))];ids={group[0]:0}
    for p in group:
        for gen in (a,b):
            nxt=tuple(gen[i] for i in p)
            if nxt not in ids:ids[nxt]=len(group);group.append(nxt)
    rev={w:x for x,w in enumerate(chart)}
    image=[[rev[action(p,v)] for v in chart] for p in group]
    orbit=[min(row[x] for row in image) for x in range(83)]
    os=sorted(set(orbit));orbit=[os.index(y) for y in orbit]
    return group,ids,chart,image,orbit
def ranges():
    group,ids,chart,image,orb=setup();n=max(orb)+1
    masks=list(range(1<<(n-1)))
    inv=[ids[tuple(inverse(list(p)))] for p in group]
    rng=random.Random(102400)
    # First try the actual relative moves. Then test generator pairs produced by
    # Nielsen moves, so that the two chosen updates still generate the whole group.
    pairs=[(1,2)]
    def comp(a,b):return ids[tuple(group[a][i] for i in group[b])]
    for _ in range(128):
        a,b=rng.choice(pairs);pairs.append(rng.choice([(comp(a,b),b),(a,comp(a,b)),(inv[a],b),(a,inv[b])]))
    for a,b in dict.fromkeys(pairs):
        for mask in masks[1:]:
            read=[];covered=set()
            for o in range(n):
                move=(a,b)[mask>>o&1];rest={i for i,k in enumerate(orb) if k==o}
                while rest:
                    start=min(rest);x=start;cycle=[]
                    while x in rest:
                        cycle.append(x);rest.remove(x);x=image[move][x]
                    chosen=cycle[:2*(len(cycle)//2):2]
                    read.extend(chosen)
                    if chosen:covered.add(o)
            if len(read)<37 or len(covered)<n:continue
            # Require both moves to occur and retain a representative of every orbit.
            R=[next(x for x in read if orb[x]==o) for o in range(n)]
            R+=rng.sample(sorted(set(read)-set(R)),37-n)
            rule=dict(mask=mask,moves=[a,b],read=sorted(R),orbit=orb,maximum=len(read))
            return rule
    raise ValueError('no control')
def main():
    group,ids,chart,image,orb=setup();rule=ranges();n=len(group)
    a,b=rule['moves'];mask=rule['mask'];R=rule['read']
    data=json.loads((ROOT/'data/corpus.json').read_text());rows=[data['full'][k] for k in data['names']]
    rng=random.Random(102401);words=[];planted=[]
    for row in rows:
        s=tuple(range(8));word=rng.choices(R,k=len(row));out=[]
        for x in word:
            out.append(image[ids[s]][x]);p=group[(a,b)[mask>>orb[x]&1]];s=tuple(s[i] for i in p)
        planted.append(out);words.append(word)
    assert len(set(sum(words,[])))==37
    (HERE/'plant.json').write_text(json.dumps(dict(rule=rule,rows=planted,words=words),separators=(',',':')))
    inv=[ids[tuple(inverse(list(p)))] for p in group]
    with (HERE/'tables').open('w') as f:
        print(n,max(orb)+1,file=f);print(*orb,file=f)
        for g in group:
            iv=group[inv[ids[g]]];print(*(ids[tuple(iv[i] for i in p)] for p in group),file=f)
        for row in image:print(*row,file=f)
        print(*inv,file=f)
    for name,pages in [('actual',rows),('plant',planted)]:
        with (HERE/(name+'.rows')).open('w') as f:
            for row in pages:print(len(row),*row,file=f)
    print(n,rule)
if __name__=='__main__':main()
