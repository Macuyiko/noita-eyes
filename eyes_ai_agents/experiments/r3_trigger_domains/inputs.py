from pathlib import Path
import sys, random, json, hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
from experiments.r3_k27_seeded_screen.run import build_G


def maps(s):
    rot=[(i+s)%83 for i in range(83)]
    faro=[0]+[v for k in range(41) for v in (1+k,42+k)]
    return [
        [rot[26-i if i<27 else i] for i in range(83)],
        [v if v<27 else 109-v for v in rot],
        [faro[v] for v in rot],
        list(range(82,-1,-2))+list(range(1,82,2)),
        [pow(v,81,83) for v in rot],
    ]


def write(path,rows):
    path.write_text('\n'.join(' '.join(map(str,r)) for r in rows)+'\n')


def main():
    corpus=list(load_corpus().values())
    rows=[r[1:] for r in corpus]
    write(HERE/'eyes.in',[(len(r),*r) for r in rows])
    jobs=[]
    for s in range(1,83):
        for kind,G in enumerate(maps(s)):
            assert sorted(G)==list(range(83))
            width=min(s,84-s,G.index(0))
            if width>0:
                jobs.append((kind,s,width,*G))
    write(HERE/'eyes.jobs',jobs)
    for s in range(27,57):
        for kind,(g,name) in enumerate(zip(maps(s),('G_REV27','G_REV_TAIL','G_FARO82','G_MONGEAN','G_INV83'))):
            if 0 not in g[:27]:
                assert g==build_G(name,s)
    rng=random.Random(1053)
    info=[]
    for i,(kind,s,k,*G) in enumerate(j for j in jobs if j[1] in (28,37,42,54) and j[2]>=20):
        key=rng.sample(range(83),83)
        ct=[]
        for row in rows:
            deck=key[:];out=[]
            for h in (rng.randrange(k) for _ in row):
                out.append(deck[h])
                if h==0:
                    deck=[deck[x] for x in G]
                else:
                    deck=deck[s:]+deck[:s]
            ct.append(out)
        tag=f'plant{i}'
        write(HERE/(tag+'.in'),[(len(r),*r) for r in ct])
        write(HERE/(tag+'.jobs'),[(kind,s,k,*G)])
        info.append(dict(tag=tag,key_sha256=hashlib.sha256(bytes(key)).hexdigest()))
    (HERE/'plants.json').write_text(json.dumps(info))


if __name__=='__main__':
    main()
