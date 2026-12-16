"""Full-panel placements against the three-character packet-lane signature."""
import csv
import json
import re
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent


def scan(fields,bits):
    tagged=[t for t,b in enumerate(bits) if b]
    wanted=len(tagged)
    n=len(bits)
    candidates=[]
    total=0
    for key,text in fields:
        for i in range(len(text)-n+1):
            total+=1
            yes=set()
            for t in tagged:
                yes.add(text[i+t])
                if len(yes)>3:
                    break
            else:
                if sum(text.count(c,i,i+n) for c in yes)==wanted:
                    candidates.append((key,i,''.join(sorted(yes))))
    return dict(total=total,count=len(candidates),examples=candidates[:10])


def main():
    source=HERE/'book_source/resources/common.csv'
    with source.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        en=next(reader).index('en')
        raw=[(f'{i}/{r[0]}',r[en]) for i,r in enumerate(reader,2) if len(r)>en]
    corpus=HERE.parent/'data/corpus.json'
    prior=HERE/'packet_class_returns.json'
    data=json.loads(corpus.read_bytes())['full']
    labels=set(json.loads(prior.read_bytes())['orbit_containing_26']['H5'])
    results={}
    assert scan([('plant','abxcdexfg')],[False,False,True,False,False,False,True,False,False])['count']==1
    assert scan([('bad','axxcdexfg')],[False,False,True,False,False,False,True,False,False])['count']==0
    for name in ('letters','space'):
        fields=[(k,re.sub('[^a-z]' if name=='letters' else '[^a-z]+',
                          '' if name=='letters' else ' ',s.replace(r'\n',' ').lower()).strip())
                for k,s in raw]
        result={}
        for p,row in data.items():
            bits=[x in labels for x in row[1:]]
            result[p]=[scan(fields,bits),scan(fields,bits[len(bits)//2:]+bits[:len(bits)//2])]
        results[name]=result
    return dict(results=results,coordinates='raw[1:end), offsets after normalization',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,corpus,prior,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
