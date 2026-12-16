"""Fingerprint a static ciphertext symbol by its entire incidence in a panel."""
from pathlib import Path
import csv
import hashlib
import json
import random
from collections import Counter
import numpy as np
from scipy.sparse import csr_matrix

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
TRAIN=('E1','W2','E4')


def load_sources():
    game=HERE/'book_source/resources/common.csv'
    with game.open(encoding='utf-8-sig',newline='') as f:
        translation=' '.join((r.get('en') or '').replace(r'\n',' ') for r in csv.DictReader(f))
    out={}
    for form in ('letters','space'):
        norm=' '.join(''.join(c if c.isalpha() else ' ' for c in translation.lower()).split())
        if form=='letters':norm=norm.replace(' ','')
        out['game_'+form]=(norm,game)
        for lang,file in [('en',HERE/f'english_grimm_source/en_{form}.txt'),('fi',HERE/f'lumikki_rank_source/fi_{form}.normalized.txt')]:
            out[lang+'_'+form]=(file.read_text(encoding='utf-8').strip(),file)
    return out


class Index:
    def __init__(self,text):
        self.n=len(text)
        self.data={}
        for c,count in Counter(text).items():
            # All five static letters must occur somewhere in the candidate book.
            pos=np.fromiter((i for i,v in enumerate(text) if v==c),np.int32,count)
            gap=np.diff(np.concatenate(([-1],pos,[len(text)])))
            self.data[c]=(pos,gap,np.minimum(gap[1:-1],255).astype(np.uint8).tobytes())

    def starts(self,c,row,x):
        pos,gaps,encoded=self.data[c]
        pattern=np.flatnonzero(row==x)
        n=len(row)
        assert n<255
        if not len(pattern):
            ok=np.flatnonzero(gaps>n)
            left=np.r_[-1,pos][ok]+1
            right=np.r_[pos,self.n][ok]-n
            # Inclusive ranges. Only materialize if needed by a surviving join.
            return left,right
        a,b=pattern[0],n-1-pattern[-1]
        if len(pattern)==1:
            idx=np.flatnonzero((gaps[:-1]>a)&(gaps[1:]>b))
        else:
            needle=np.diff(pattern).astype(np.uint8).tobytes()
            matches=[]
            j=encoded.find(needle)
            while j>=0:
                if gaps[j]>a and gaps[j+len(pattern)]>b:matches.append(j)
                j=encoded.find(needle,j+1)
            idx=np.asarray(matches,dtype=int)
        start=pos[idx]-a
        # Sentinel distances implement the endpoint conditions as for internal gaps.
        return start,start


def scan(rows,text):
    ix=Index(text)
    rows={p:np.asarray(row) for p,row in rows.items()}
    pairs=[(x,c) for x in range(83) for c in ix.data]
    stages=[]
    hit={}
    for p in list(TRAIN)+[p for p in rows if p not in TRAIN]:
        keep=[]
        for x,c in pairs:
            a,b=ix.starts(c,rows[p],x)
            if len(a):keep.append((x,c))
        pairs=keep
        stages.append([p,len(keep)])
    # Represent each single-panel candidate support by a boolean vector packed
    # into a Python integer. AND then tests an exact shared passage start.
    for x,c in pairs:
        support=[]
        for p,row in rows.items():
            a,b=ix.starts(c,row,x)
            bits=np.zeros(ix.n-len(row)+1,dtype=np.uint8)
            if np.array_equal(a,b):bits[a]=1
            else:
                diff=np.zeros(len(bits)+1,dtype=np.int32)
                np.add.at(diff,a,1)
                np.add.at(diff,b+1,-1)
                bits=(diff[:-1].cumsum()>0)
            support.append(int.from_bytes(np.packbits(bits,bitorder='little').tobytes(),'little'))
        hit[x,c]=support
    return stages,hit


def first_five(hit):
    # A clique alone is insufficient: intersect all source-offset supports on each panel.
    # Use the rarest-support panel first for each attempted additional assignment.
    keys=sorted(hit)
    from itertools import combinations
    edges={a:set() for a in keys}
    for a,b in combinations(keys,2):
        if a[0]!=b[0] and a[1]!=b[1] and all(x&y for x,y in zip(hit[a],hit[b])):
            edges[a].add(b)
    counts=Counter()
    best=[]
    def visit(chosen,options,support):
        nonlocal best
        if len(chosen)>len(best):best=chosen
        if len(chosen)==5:return chosen,support
        for k in sorted(options):
            new=hit[k] if support is None else [x&y for x,y in zip(support,hit[k])]
            if all(new):
                counts[len(chosen)+1]+=1
                out=visit(chosen+[k],options&edges[k],new)
                if out:return out
        return None
    result=visit([],set(keys),None)
    return dict(unary=len(keys),pair_edges=sum(map(len,edges.values())),max_up_to_five=len(best),best=best,
                first=result and dict(key=result[0],starts=[(x&-x).bit_length()-1 for x in result[1]]),
                nodes=counts)


def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    sources=load_sources()
    rng=random.Random(1432)
    text=sources['en_letters'][0]
    chars='jkvxz'
    slots=rng.sample(range(83),5)
    codes=dict(zip(chars,slots))
    plant={}
    unused=sorted(set(range(83))-set(slots))
    for p,row in raw.items():
        start=rng.randrange(len(text)-len(row))
        plant[p]=[codes[c] if c in codes else rng.choice(unused) for c in text[start:start+len(row)]]
    stages,hits=scan(plant,text)
    assert all((v,c) in hits for c,v in codes.items() if any(v in r for r in plant.values()))
    recovered=first_five(hits)
    assert recovered['first']
    results=[]
    for name,(book,path) in sources.items():
        for head in (0,1):
            rows={p:r[head:] for p,r in raw.items()}
            stages,hits=scan(rows,book)
            result=first_five(hits)
            results.append(dict(name=name,head=head,stages=stages,**result))
            print(name,head,result['unary'],result['max_up_to_five'],result['best'],flush=True)
    paths={src,Path(__file__),*(v[1] for v in sources.values())}
    out=dict(results=results,plant=recovered,plant_key=codes,coords='raw[h,end), h=0 or1; an independent forward offset per panel; retrospective',
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,ensure_ascii=False))

if __name__=='__main__':main()
