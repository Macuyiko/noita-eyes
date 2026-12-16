"""Look for individually supported in-game quotations with recurring static letters."""
from collections import defaultdict
from pathlib import Path
import hashlib
import csv
import json
import numpy as np
from static_source_fingerprints import HERE,ROOT,Index


def best(ix,row,eligible):
    """Two occurrences before the cut and one after, all exactly matched."""
    cut=2*len(row)//3
    by_start=defaultdict(list)
    for x in sorted(set(row)):
        if np.count_nonzero(row[:cut]==x)<2 or not np.any(row[cut:]==x):continue
        for c in ix.data:
            offsets,_=ix.starts(c,row,x)
            for start in offsets:
                if eligible[start]>=len(row):
                    by_start[int(start)].append((int(x),c))
    if not by_start:return 0,0,None
    n=max(map(len,by_start.values()))
    tied=[k for k in by_start if len(by_start[k])==n]
    a=min(tied)
    return n,len(tied),(a,by_start[a])


def main():
    game=HERE/'book_source/resources/common.csv'
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    with game.open(encoding='utf-8-sig',newline='') as f:
        table=csv.reader(f)
        english=next(table).index('en')
        entries=[(r[0],r[english].replace(r'\n',' ')) for r in table if len(r)>english]
    summary=[]
    for style in ('letters','space','case'):
        def norm(t):
            if style!='case':t=''.join(c if c.isalpha() else ' ' for c in t.lower())
            t=' '.join(t.split())
            return t.replace(' ','') if style=='letters' else t
        fields=[(k,norm(t)) for k,t in entries if len(norm(t))>=98]
        assert fields
        text=''.join(t for k,t in fields)
        ix=Index(text)
        eligible=np.concatenate([np.arange(len(t),0,-1) for _,t in fields])
        boundaries=np.cumsum([len(t) for _,t in fields])
        cases=[]
        for shift in (0,13,26,39,52,65,78,91):
            strongest=0
            winners=[]
            for p,raw in rows.items():
                for h in (0,1):
                    row=np.roll(np.array(raw[h:]),-shift)
                    n,count,w=best(ix,row,eligible)
                    if n<strongest:continue
                    if n>strongest:
                        strongest=n
                        winners=[]
                    if w:
                        start,m=w
                        entry=int(np.searchsorted(boundaries,start,side='right'))
                        assert start+len(row)<=boundaries[entry]
                        winners.append(dict(panel=p,header=h,entry=fields[entry][0],
                                            offset=int(start-(boundaries[entry-1] if entry else 0)),bindings=m,ties=count))
            cases.append(dict(shift=shift,best=strongest,winners=winners))
        print(style,len(fields),[c['best'] for c in cases],flush=True)
        summary.append(dict(style=style,fields=len(fields),cases=cases))
    # Independent planted excerpt. The three bindings have positive training
    # and suffix evidence by construction; all other output pairs unrestricted.
    t='aabbccxyzabc'
    row=np.array([1,1,2,2,3,3,4,5,6,1,2,3])
    assert best(Index(t),row,np.arange(len(t),0,-1))[0]==3
    paths=[corpus,game,Path(__file__),HERE/'static_source_fingerprints.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(summary=summary,coords='one panel raw[h,end), source offsets within one normalized entry; exposed',
       hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
