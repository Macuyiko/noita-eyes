"""Exact word-prefix substitution compatibility and frozen continuation prediction."""
import csv,itertools,json,random,re
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256

def tokenize(text,visible):
    words=re.findall(r'[^\W\d_]+',text.replace(r'\n',' ').casefold(),re.UNICODE)
    edges=[];starts=[]
    for i,w in enumerate(words):
        starts.append(len(edges))
        edges.extend((w[:j],c) for j,c in enumerate(w))
        if visible and i+1<len(words):edges.append((w,' '))
    return edges,starts

def assess(edges,start,row):
    f={};inverse={};train=2*len(row)//3;pred=0;survived=False
    for i,c in enumerate(row):
        if i==train:frozen=f.copy();survived=True
        e=edges[start+i];key=(e[0],c)
        if f.get(e,c)!=c or inverse.get(key,e[1])!=e[1]:return survived,False,pred
        if i>=train and e in frozen:pred+=1
        f[e]=c;inverse[key]=e[1]
    return survived,True,pred

def control(edges,start,size,rng):
    maps={};avail=defaultdict(lambda:list(range(83)));out=[]
    for edge in edges[start:start+size]:
        if edge not in maps:
            pool=avail[edge[0]];maps[edge]=pool.pop(rng.randrange(len(pool)))
        out.append(maps[edge])
    return out

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',Path(__file__)]
    panels={n:w[1:] for n,w in json.loads(files[0].read_bytes())['full'].items()}
    triples=defaultdict(set)
    for w in panels.values():
        for i in range(len(w)-2):triples[tuple(w[i:i+3])].add(i+1)
    assert all(len(s)==1 for s in triples.values())
    with files[1].open(encoding='utf-8-sig',newline='') as fh:
        reader=csv.reader(fh);langs=next(reader)[1:12]
        fields=list(reader)
    results={}
    for visible in (True,False):
        rng=random.Random(2014+visible);summary=Counter();languages={};examples=[];positive=[]
        for col,lang in enumerate(langs,1):
            totals=Counter()
            for row in fields:
                if len(row)<=col:continue
                edges,starts=tokenize(row[col],visible)
                if len(edges)<min(map(len,panels.values())):continue
                for n,w in panels.items():
                    for start in starts:
                        if start+len(w)>len(edges):break
                        pre,full,pred=assess(edges,start,w)
                        totals['fits_tested']+=1;totals['prefix_survivors']+=pre;totals['full_survivors']+=full
                        if full:
                            totals['with_prediction']+=pred>0
                            if len(examples)<15:examples.append([lang,row[0],n,start,pred])
                if len(positive)<9 and len(edges)>=136 and len(starts)>12:
                    size=len(list(panels.values())[len(positive)])
                    opts=[i for i in starts if i+size<=len(edges)]
                    start=rng.choice(opts);ct=control(edges,start,size,rng)
                    pre,full,pred=assess(edges,start,ct);assert pre and full
                    positive.append(dict(field=row[0],start=start,size=size,frozen_correct=pred))
            languages[lang]=dict(totals);summary.update(totals)
        results[str(visible)]=dict(total=dict(summary),languages=languages,examples=examples,control=positive)
        print(visible,dict(summary),examples[:2],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,unique_trigrams=len(triples),coords='Raw1 bodies, same deterministic reversibly readable word start and arbitrary injective output map per preceding plaintext prefix within word. Space emitted at word end or omitted with silent reset. Every normalized word-initial start tested separately per field and panel, casefolded Unicode letters, punctuation breaks, no field joins. All target exposed; fit first two-thirds, freeze existing mappings, count forced continuing predictions separately from completeness.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
