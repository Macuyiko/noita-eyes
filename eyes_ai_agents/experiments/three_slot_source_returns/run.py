import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path

import numpy as np
from numba import njit


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/'data/corpus.json'
BOOKS={
    'grimm_en':'experiments/english_grimm_source/raw_2591.txt',
    'grimm_fi':'experiments/lumikki_rank_source/raw_collection.txt',
    'holmes':'experiments/homophonic_language/resources/en.txt',
    'kjv':'experiments/formulaic_source/bible.raw.txt',
    'kalevala_crawford':'experiments/kalevala_source/resources/text.bin',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def body(raw):
    text=unicodedata.normalize('NFC',raw.decode('utf-8-sig'))
    lines=text.splitlines()
    start=next(i for i,line in enumerate(lines) if re.match(r'^\*\*\*\s*START OF',line,re.I))
    stop=next(i for i,line in enumerate(lines) if re.match(r'^\*\*\*\s*END OF',line,re.I))
    assert start<stop
    return '\n'.join(lines[start+1:stop])


def profiles(text):
    lower=text.lower()
    yield 'letters',''.join(c for c in lower if c.isalpha())
    yield 'words',' '.join(''.join(c if c.isalpha() else ' ' for c in lower).split())
    yield 'visible',' '.join(''.join(c if c.isprintable() else ' ' for c in text).split())


def arrays(text):
    values=sorted(set(text))
    symbols={x:i for i,x in enumerate(values)}
    return np.fromiter((symbols[x] for x in text),np.uint16,len(text)),len(values)


def returns(row):
    last={}
    pairs=[]
    for t,c in enumerate(row):
        if c in last:
            pairs.append((last[c],t))
        last[c]=t
    return sorted(pairs,key=lambda x:(x[1]-x[0],x[0]))


def filter_returns(values,panel):
    slots=np.arange(len(values)-len(panel)+1,dtype=np.int32)
    count=0
    for a,b in returns(panel):
        first,last=values[slots+a],values[slots+b]
        keep=np.zeros(len(slots),dtype=np.bool_)
        for t in range(a+1,b):
            here=values[slots+t]
            keep |= (here==first)|(here==last)
        slots=slots[keep]
        count+=1
        if not len(slots):
            break
    return slots,count


def signature(word):
    names={}
    return ''.join(str(names.setdefault(int(x),len(names))) for x in word)


@njit(cache=True)
def find(parent,node):
    while parent[node]!=node:
        parent[node]=parent[parent[node]]
        node=parent[node]
    return node


@njit(cache=True)
def capacity(values,slots,panel,range_size):
    q=len(slots)
    keep=np.zeros(q,dtype=np.bool_)
    for i,at in enumerate(slots):
        parent=np.arange(83+range_size)
        used=np.zeros(83+range_size,np.bool_)
        for j,c in enumerate(panel):
            p=83+values[at+j]
            parent[find(parent,p)]=find(parent,c)
            used[c]=True
            used[p]=True
        cards=np.zeros(83+range_size,np.int16)
        inputs=np.zeros(83+range_size,np.int16)
        for node,v in enumerate(used):
            if v:
                root=find(parent,node)
                if node<83:
                    cards[root]+=1
                else:
                    inputs[root]+=1
        keep[i]=all_cards_fit(cards,inputs)
    return slots[keep]


@njit(cache=True)
def all_cards_fit(cards,inputs):
    # Candidate incidence groups may merge in the real chart. The sum of
    # label half-counts can only increase when they merge.
    distinct=np.sum(inputs)
    return distinct>=np.sum(cards//2) and 3*distinct>=np.sum(cards)


def filter_motifs(values,slots,entries):
    for at,allowed in entries:
        slots=np.asarray([i for i in slots if signature(values[i+at:i+at+6]) in allowed],dtype=np.int32)
    return slots


def all_h1(values,size,raw):
    max_start=len(values)-size+1
    count=np.zeros(max_start,dtype=np.uint8)
    for t in range(41-raw,71-raw):
        count+=values[t:t+max_start]==values[t+35:t+35+max_start]
    high=int(count.max())
    return count,high,int(np.count_nonzero(count==high))


def list_motifs(doc,name,raw):
    return [(at-raw,frozenset(item['witnesses'])) for item in doc['motifs'].values()
            for n,at in item['windows'] if n==name and at>=raw]


def record_offsets(v):
    return dict(n=len(v),sha=sha(np.asarray(v,dtype='<i4').tobytes()),first=v[:8].tolist())


def physical(recipe,deck,word):
    state=list(deck)
    assert sorted(state)==list(range(83))
    out=[]
    for value in word:
        h=2*value+1
        t=h+1
        z=recipe[value]
        out.append(state[h])
        state[h],state[t],state[z]=state[z],state[h],state[t]
    return out


def controls(ct,motif,key):
    rng=random.Random(1198)
    result=[]
    for name in ct['names']:
        row=ct['full'][name]
        fit=key['panels'][name]
        word=fit['word']
        assert physical(key['recipe'],fit['deck'],word)==row
        for merges in (False,True):
            actual=[x//2 if merges else x for x in word]
            start=rng.randrange(97,250)
            carrier=np.asarray(rng.choices(range(41),k=440),dtype=np.uint16)
            carrier[start:start+len(row)]=actual
            r,_=filter_returns(carrier,row)
            assert start in r
            if not merges:
                r=filter_motifs(carrier,r,list_motifs(motif,name,0))
                r=capacity(carrier,r,np.asarray(row,np.uint16),41)
                assert start in r
            if name=='E2':
                scores,hi,_=all_h1(carrier,len(row),0)
                assert hi==30 and scores[start]==30
                r=r[scores[r]==30]
                assert start in r
            result.append(dict(panel=name,merged=merges,planted_offset=start,passing=record_offsets(r)))
    for _ in range(100):
        row=rng.choices(range(8),k=14)
        chars=rng.choices(range(7),k=49)
        filtered,_=filter_returns(np.asarray(chars,np.uint16),row)
        expected=[j for j in range(len(chars)-len(row)+1)
                  if all(chars[j+a] in chars[j+a+1:j+b] or chars[j+b] in chars[j+a+1:j+b] for a,b in returns(row))]
        assert filtered.tolist()==expected
    return result


def main():
    file=CORPUS.read_bytes()
    ct=json.loads(file)
    assert sum(map(len,ct['full'].values()))==1036
    old=ROOT/'experiments/three_slot_local_words/result.json'
    motif=json.loads(old.read_bytes())
    assert motif['corpus_sha256']==sha(file)
    witness=ROOT/'experiments/three_slot_joint_partition/all_93.json'
    key=json.loads(witness.read_bytes())
    # Calibration is used separately from the exact search.
    positives=controls(ct,motif,key)
    res=dict(corpus_sha256=sha(file),code_sha256=sha(Path(__file__).read_bytes()),
             motif_sha256=sha(old.read_bytes()),witness_sha256=sha(witness.read_bytes()),
             controls=positives,cases=[])
    for name,path in BOOKS.items():
        blob=(ROOT/path).read_bytes()
        for label,text in profiles(body(blob)):
            native,size=arrays(text)
            case=dict(book=name,path=path,source_sha256=sha(blob),profile=label,chars=len(native),
                      normalized_sha256=sha(text.encode()),alphabet=size,frames=[])
            for raw in (0,1,3):
                report=dict(raw=raw,panels={})
                for p in ct['names']:
                    row=ct['full'][p][raw:]
                    hom,applied=filter_returns(native,row)
                    one=filter_motifs(native,hom,list_motifs(motif,p,raw))
                    cap=capacity(native,one,np.asarray(row,np.uint16),size)
                    result=dict(eligible=len(native)-len(row)+1,after_returns=record_offsets(hom),
                                applied=applied,after_exact_motifs=record_offsets(one),
                                after_capacity=record_offsets(cap))
                    if p=='E2':
                        scores,hi,points=all_h1(native,len(row),raw)
                        result.update(h1_max=hi,h1_max_ties=points,
                                      h1_exact_all=int(np.count_nonzero(scores==30)),
                                      h1_exact_after_returns=record_offsets(hom[scores[hom]==30]),
                                      h1_exact_after_capacity=record_offsets(cap[scores[cap]==30]),
                                      h1_max_after_returns=int(scores[hom].max()) if len(hom) else None)
                    report['panels'][p]=result
                case['frames'].append(report)
            res['cases'].append(case)
            dest=HERE/'result.json'
            temp=dest.with_suffix('.tmp')
            temp.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
            temp.replace(dest)
            first=case['frames'][0]['panels']
            print(name,label,len(native),[first[p]['after_returns']['n'] for p in ct['names']],
                  [first[p]['after_capacity']['n'] for p in ct['names']],first['E2']['h1_max'],flush=True)


if __name__=='__main__':
    main()
