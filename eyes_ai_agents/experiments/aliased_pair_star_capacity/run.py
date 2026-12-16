import hashlib
import itertools
import json
import math
import random
from pathlib import Path
import codec

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def census(rows,offset):
    neighbors={c:{}for row in rows for c in row[offset:]};first={}
    for panel,row in enumerate(rows):
        for j in range(offset,len(row)):
            first.setdefault(row[j],[panel,j])
        for j in range(offset,len(row)-1):
            a,b=row[j:j+2]
            if a!=b:
                neighbors[a].setdefault(b,[panel,j]);neighbors[b].setdefault(a,[panel,j])
    bounds=[]
    for n in range(3,21):
        need=sum(max(1,math.ceil(len(v)/(2*n-4)))for v in neighbors.values())
        bounds.append(dict(cards=n,required_pairs=need,available_pairs=n*(n-1)//2,passes=need<=n*(n-1)//2))
    high=sorted(c for c,v in neighbors.items()if len(v)>24)
    cert={str(c):[[other,*neighbors[c][other]]for other in sorted(neighbors[c])[:25]]for c in high[:9]}
    return dict(offset=offset,alphabet=len(neighbors),degrees={str(c):len(v)for c,v in sorted(neighbors.items())},
        bounds=bounds,high_degree_labels=high,nine_high_certificates=cert,first_occurrences={str(c):v for c,v in sorted(first.items())})

def small():
    words=0
    for n in range(3,7):
        for word in itertools.product(range(n-2),repeat=5):
            deck=list(range(n));previous=None
            for symbol in word:
                j=symbol+2;edge=tuple(sorted((deck[1],deck[j])))
                if previous is not None:assert edge!=previous and len(set(edge)&set(previous))==1
                previous=edge;deck[0],deck[1],deck[j]=deck[1],deck[j],deck[0]
            words+=1
    edges=list(itertools.combinations(range(4),2));charts=0
    for colors in itertools.product(range(3),repeat=6):
        fibers={c:[] for c in set(colors)}
        for e,c in zip(edges,colors):fibers[c].append(e)
        nb={c:set()for c in fibers}
        for i,e in enumerate(edges):
            for j,f in enumerate(edges):
                if i!=j and set(e)&set(f) and colors[i]!=colors[j]:nb[colors[i]].add(colors[j])
        assert all(len(nb[c])<=4*len(fibers[c])for c in fibers)
        assert sum(max(1,math.ceil(len(nb[c])/4))for c in fibers)<=6
        charts+=1
    return dict(input_words=words,all_four_card_three_color_charts=charts)

def physical_sources(lengths):
    result=[]
    for n,maker in [(14,codec.chart14),(15,codec.chart15)]:
        chart=maker();fibers=codec.validate_chart(chart,n);assert len(fibers)==83
        for seed in [839000+n,839100+n]:
            rng=random.Random(seed);key=rng.sample(range(n),n);inputs=[[rng.randrange(n-2)for _ in range(length)]for length in lengths]
            rows=[codec.encrypt(word,key,chart)for word in inputs]
            assert [codec.decrypt(row,key,chart)for row in rows]==inputs
            assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
            c=census(rows,0);assert c['bounds'][n-3]['passes']
            result.append(dict(cards=n,seed=seed,key=key,key_hash=digest(key),inputs=inputs,rows=rows,
                chart=[[list(e),v]for e,v in sorted(chart.items())],census=c))
    return result

def pattern(row):
    seen={};return [seen.setdefault(c,len(seen))for c in row]

def counterexamples():
    result=[]
    for n,maker in [(14,codec.chart14),(15,codec.chart15)]:
        chart=maker();rng=random.Random(839200+n);found={};counts={}
        for trial in range(8192):
            history=[rng.randrange(n-2)for _ in range(64)];deck=list(range(n))
            for v in history:
                j=v+2;deck[0],deck[1],deck[j]=deck[1],deck[j],deck[0]
            output=codec.encrypt([0,1,2],deck,chart);p=tuple(pattern(output));counts[p]=counts.get(p,0)+1
            if p in [(0,1,0),(0,1,2)]:found.setdefault(p,dict(trial=trial,history=history,entry=deck,output=output,pattern=list(p)))
        result.append(dict(cards=n,seed=839200+n,histories=8192,length=64,fixed_word=[0,1,2],
            counts={str(p):v for p,v in counts.items()},found=[found[p]for p in sorted(found)]))
    return result

def main():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    x=json.loads(corpus.read_bytes());rows=[x['full'][n]for n in x['names']];assert sum(map(len,rows))==1036
    controls=physical_sources(list(map(len,rows)));save('sources.json',controls)
    inv=[]
    for seed in range(839300,839304):
        mapping=random.Random(seed).sample(range(83),83);renamed=[[mapping[c]for c in row]for row in rows]
        inv.append(dict(seed=seed,cases=[census(renamed,offset)for offset in range(3)]))
    result=dict(small=small(),actual=[census(rows,offset)for offset in range(3)],
        counterexamples=counterexamples(),renamings=inv,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'codec.py',HERE/'run.py',HERE/'sources.json']})
    save('result.json',result)
    for a in result['actual']:print('ACTUAL offset',a['offset'],'required14',a['bounds'][11]['required_pairs'],'available91','minimum_passing_cards',next(b['cards']for b in a['bounds']if b['passes']))
    for c in result['counterexamples']:print('ISO COUNTEREXAMPLE',c['cards'],'found',len(c['found']))

if __name__=='__main__':main()
