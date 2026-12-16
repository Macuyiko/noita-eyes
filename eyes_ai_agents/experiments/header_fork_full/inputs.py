from pathlib import Path
import json,random,sys,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(HERE.parent/'naugam_passage_slots')]
from merge import merged
from eyes import load_corpus
def save(tag,rows,jobs):
    (HERE/(tag+'.in')).write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
    (HERE/(tag+'.jobs')).write_text('\n'.join(' '.join(map(str,j)) for j in jobs))
def move(deck,h,d,s):
    c=deck[h]
    j=(h+d)%83
    deck[h],deck[j]=deck[j],deck[h]
    deck[:]=deck[-s:]+deck[:-s]
    return c
def main():
    corpus=list(load_corpus().values());jobs=[]
    for (d,s),(k,m) in sorted(merged(37).items()):
        if k!=37:continue
        for p in range(37):
            if not (m[0]>>p&1) or (p-d)%83>=37:continue
            jobs.append((d,s,p,33))
            if (p-2*d)%83<37:jobs.append((d,s,p,27))
    save('eyes',corpus,jobs)
    for case in [33,27]:
        rng=random.Random(1036+case);d,s,p=7,34,24
        key=list(range(83));rng.shuffle(key)
        places={77:p,case:(p-d)%83}
        if case==27:places[33]=(p-2*d)%83
        else:places[27]=2
        for c,j in places.items():
            old=key.index(c);key[j],key[old]=key[old],key[j]
        while True:
            decks=[key.copy(),key.copy()];word=[]
            start=[27,33]
            for deck,c in zip(decks,start):move(deck,deck.index(c),d,s)
            for t in range(20):
                h=rng.randrange(37);word.append(h)
                for deck in decks:move(deck,h,d,s)
            h=decks[0].index(77)
            if h<37 and decks[1][h]==33:break
        word.append(h)
        rows=[];heads=[]
        for i,r in enumerate(corpus):
            deck=key.copy();w=[rng.randrange(37) for _ in r]
            if i in (6,8):w[:22]=[key.index(27 if i==6 else 33),*word]
            if i==7:w[0]=p
            heads.append(w);rows.append([move(deck,h,d,s) for h in w])
        tag='plant'+str(case)
        save(tag,rows,[(d,s,p,case)])
        (HERE/(tag+'.json')).write_text(json.dumps(dict(key=key,words=heads)))
if __name__=='__main__':main()
