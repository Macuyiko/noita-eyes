"""Punctuation-preserving source screens and a blind physical pivot-cipher control."""
from itertools import combinations
import csv
import json
import hashlib
import random
import re
import numpy as np

from static_source_fingerprints import HERE,ROOT,Index,scan,first_five


def direct(book,row,offset,key):
    return all((a==x)==(b==c) for a,b in zip(row,book[offset:offset+len(row)],strict=True) for x,c in key)


def oracle():
    rng=random.Random(143201)
    for _ in range(40):
        t=''.join(rng.choices('ab. ',k=90))
        row=np.array(rng.choices([0,1,2],k=9))
        ix=Index(t)
        for c in set(t):
            for x in range(4):
                l,r=ix.starts(c,row,x)
                got={i for a,b in zip(l,r) for i in range(a,b+1)}
                assert got=={i for i in range(len(t)-len(row)+1) if direct(t,row,i,[(x,c)])}


def physical(raw,text):
    rng=random.Random(143202)
    alphabet=sorted(set(text))
    aux='bkmpv'
    chart=rng.sample(range(83),83)
    pairs=list(combinations(range(13),2))
    commands=dict(zip([c for c in alphabet if c not in aux],rng.sample(list(combinations(range(1,13),2)),len(alphabet)-5),strict=True))
    normal=dict(zip(pairs,chart[:78],strict=True))
    key=dict(zip(aux,chart[78:],strict=True))
    root=rng.sample(range(13),13)
    starts={}
    ct={}
    for p,r in raw.items():
        d=root.copy()
        starts[p]=rng.randrange(len(text)-len(r)+1)
        ct[p]=[]
        for c in text[starts[p]:starts[p]+len(r)]:
            if c in key:
                ct[p].append(key[c])
            else:
                i,j=commands[c]
                ct[p].append(normal[tuple(sorted((d[i],d[j])))])
                d[0],d[i],d[j]=d[i],d[j],d[0]
    stages,hit=scan(ct,text)
    recovered=first_five(hit)
    assert recovered['first']
    found=recovered['first']['key']
    assert set(found)=={(v,k) for k,v in key.items()}
    offsets={}
    for i,(p,row) in enumerate(ct.items()):
        mask=(1<<len(text))-1
        for k in found:mask &= hit[k][i]
        assert mask>>starts[p]&1 and direct(text,row,recovered['first']['starts'][i],found)
        offsets[p]=dict(count=mask.bit_count(),true=starts[p],first=recovered['first']['starts'][i])
    # Exclude each recovered binding in turn to test for another five-binding map.
    alternatives=[first_five({k:v for k,v in hit.items() if k!=binding})['first'] for binding in found]
    print('physical recovery',dict(found),'offset counts',[x['count'] for x in offsets.values()],'alternative keys',any(alternatives),flush=True)
    return dict(found=found,starts=offsets,alternative_keys=alternatives,stage=stages,
                key_hash=hashlib.sha256(json.dumps([root,chart,key,commands],sort_keys=True).encode()).hexdigest(),
                ciphertext_hash=hashlib.sha256(json.dumps(ct,sort_keys=True).encode()).hexdigest())


def main():
    oracle()
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    eng=HERE/'english_grimm_source/en_letters.txt'
    control=physical(raw,eng.read_text(encoding='utf-8').strip())
    files={'game':HERE/'book_source/resources/common.csv','en':HERE/'english_grimm_source/raw_2591.txt','fi':HERE/'lumikki_rank_source/raw_collection.txt'}
    results=[]
    for name,path in files.items():
        if name=='game':
            with path.open(encoding='utf-8-sig',newline='') as f:
                text=' '.join((r.get('en') or '').replace(r'\n',' ') for r in csv.DictReader(f))
        else:
            text=re.split(r'^\*\*\* START OF .*?\*\*\*\s*$',path.read_text(encoding='utf-8'),flags=re.M)[1]
            text=re.split(r'^\*\*\* END OF .*?\*\*\*\s*$',text,flags=re.M)[0]
        text=' '.join(text.split())
        for head in (0,1):
            rows={p:v[head:] for p,v in raw.items()}
            stages,hits=scan(rows,text)
            r=first_five(hits)
            for i,(p,row) in enumerate(rows.items()):
                mask=(1<<len(text))-1
                for k in r['best']:mask &= hits[k][i]
                assert mask and direct(text,row,(mask&-mask).bit_length()-1,r['best'])
            results.append(dict(name=name,head=head,source_hash=hashlib.sha256(text.encode()).hexdigest(),length=len(text),stages=stages,**r))
            print('preserving case',name,head,r['unary'],r['max_up_to_five'],flush=True)
    paths=[src,eng,*files.values(),HERE/'static_source_fingerprints.py',HERE/'static_source_case.py']
    (HERE/'static_source_case.json').write_text(json.dumps(dict(results=results,control=control,coords='raw[h,end), unrestricted source start per panel; retrospective',
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
