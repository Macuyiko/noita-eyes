"""Three-panel pigeonhole source test with independent-entry fixed-head return consistency."""
import csv
from collections import defaultdict
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
from stutter_opening_sources import normalize,literal

ROOT=Path(__file__).resolve().parents[1]
def sig(word,ct):
    # For all word lengths, only CT-equal endpoints need registering positively;
    # all other identical input substrings must share that endpoint return.
    yes=set()
    for i,x in enumerate(ct):
        for j in range(i+1,len(ct)):
            if x==ct[j]:yes.add(word[i:j+1])
    return yes

def accepts(yes,word,ct):
    for sub in yes:
        k=word.find(sub)
        while k!=-1:
            if ct[k]!=ct[k+len(sub)-1]:return False
            k=word.find(sub,k+1)
    return True

def evaluate(fields,rows,fork,collect=False):
    groups=defaultdict(set)
    ns=sorted(map(len,rows))
    for txt in fields:
        for i in range(len(txt)-ns[0]+1):groups[txt[i:i+fork]].add(txt[i:i+ns[-1]])
    bypair=[]
    records=[]
    for a,b in itertools.combinations(range(3),2):
        ca,cb=rows[a],rows[b];seen=set()
        @lru_cache(None)
        def record(w,side):
            ct=(ca,cb)[side];s=sig(w,ct);return s if accepts(s,w,ct) else None
        live=0
        for g in groups.values():
            if len({s[fork] for s in g})<2:continue
            for x in {s[:len(ca)] for s in g if len(s)>=len(ca)}:
                for y in {s[:len(cb)] for s in g if len(s)>=len(cb)}:
                    if x[fork]==y[fork] or (x,y) in seen:continue
                    seen.add((x,y))
                    u=record(x,0);v=record(y,1)
                    if u is not None and v is not None and accepts(u,y,cb) and accepts(v,x,ca):
                        live+=1
                        if collect:records.append(((a,x),(b,y)))
        bypair.append([len(seen),live])
    return records if collect else bypair

def main():
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_text())['full']
    book=ROOT/'experiments/book_source/resources/common.csv'
    with book.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);langs=next(reader)[1:12];fields=list(reader)
    out={}
    for col,lang in enumerate(langs,1):
        for mode,normal in [('letters',lambda x:normalize(x,False)),('spaces',lambda x:normalize(x,True)),('literal',literal)]:
            pool=[normal(v[col]) for v in fields if len(v)>col]
            item=[]
            for texts in (pool,[v[::-1] for v in pool]):
                item.append([evaluate(texts,[rows[n][1:] for n in group],fork) for group,fork in [(('E1','W1','E2'),24),(('E4','W4','E5'),20)]])
            out[lang+'/'+mode]=item
    for side in range(2):
        for test in (0,1):
            save=[k for k,item in out.items() if all(any(v[test] for v in grp) for grp in item[side])]
            print(side,test,len(save),save)
    # A physical test at the actual group lengths with a single common ordinary
    # row: differently placed source fragments force exactly the same fork.
    import random
    rng=random.Random(1923)
    keys=[]
    for group,fork in [(('E1','W1','E2'),24),(('E4','W4','E5'),20)]:
        root=rng.sample(range(83),83);moves=[rng.sample(range(83),83) for _ in range(16)]
        pref=rng.choices(range(16),k=fork);words=[];cts=[]
        for i,n in enumerate(group):
            w=pref+[i]+rng.choices(range(16),k=len(rows[n])-2-fork)
            deck=root[:];ct=[]
            for h in w:ct.append(deck[h]);deck=[deck[x] for x in moves[h]]
            words.append(''.join(chr(256+x) for x in w));cts.append(ct)
        assert all(v[1] for v in evaluate(words,cts,fork))
        keys.append(hashlib.sha256(bytes(root+sum(moves,[]))).hexdigest())
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,plants=keys,coordinates='raw1:end, both 3-panel groups, full contiguous passages inside individual localization fields, all eligible forward starts; reverse fields as control. Pair counts deduplicate identical source words. No search expansion beyond 11 frozen languages and profiles.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,book,path.with_name('stutter_opening_sources.py'))})))
if __name__=='__main__':main()

