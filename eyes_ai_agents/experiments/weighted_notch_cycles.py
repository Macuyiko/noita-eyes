"""Minimum total slots for arbitrary per-letter cyclic output words, with repeated labels."""
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import random
from static_notch_clock import CORPUS,ties,classes

def phase(word,seq):
    if not seq:return 0
    return next((i for i in range(len(word)) if all(x==word[(i+j)%len(word)] for j,x in enumerate(seq))),None)

def contains(seq,sub):
    return any(seq[i:i+len(sub)]==sub for i in range(len(seq)-len(sub)+1))

def shortest(seqs):
    words=sorted(set(tuple(s) for s in seqs if s),key=lambda w:(-len(w),w))
    if not words:return ()
    anchor=words[0]
    for n in range(1,len(anchor)+1):
        cand=anchor[:n]
        if all(phase(cand,w) is not None for w in words):return cand
    keep=[w for i,w in enumerate(words) if not any(contains(v,w) for v in words[:i])]
    def overlap(a,b):
        return next((k for k in range(min(len(a),len(b)),0,-1) if a[-k:]==b[:k]),0)
    ov=[[overlap(a,b) for b in keep] for a in keep]
    @lru_cache(None)
    def tail(last,remaining):
        if not remaining:return ov[last][0],()
        opts=[]
        for i in range(1,len(keep)):
            if remaining>>i&1:
                score,path=tail(i,remaining^(1<<i))
                opts.append((ov[last][i]+score,(i,)+path))
        return max(opts)
    score,order=tail(0,(1<<len(keep))-2)
    order=(0,)+order
    word=tuple(x for i,j in zip(order,order[1:]+(0,)) for x in keep[i][:len(keep[i])-ov[i][j]])
    assert len(word)>len(anchor) and len(word)==sum(map(len,keep))-score
    assert all(phase(word,w) is not None for w in words)
    return word

def main():
    rng=random.Random(2080)
    for _ in range(100):
        seqs=[tuple(rng.randrange(2) for _ in range(rng.randrange(1,5))) for _ in range(3)]
        w=shortest(seqs)
        assert not any(all(phase(c,q) is not None for q in seqs) for n in range(1,len(w)) for c in product(range(2),repeat=n))
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    cls=classes([(data[k][t],data[j][u]) for edges in e.values() for (k,t),(j,u) in edges])
    assert all(k!='E3' for es in e.values() for pair in es for k,t in pair)
    out={}
    for letter in sorted(set(cls)):
        group=[x for x,c in enumerate(cls) if c==letter]
        seqs={k:[x for x in row[1:] if cls[x]==letter] for k,row in data.items()}
        w=shortest(seqs.values())
        train=shortest(v for k,v in seqs.items() if k!='E3')
        points={k:phase(w,seq) for k,seq in seqs.items()}
        assert None not in points.values()
        out[letter]=dict(labels=group,word=w,phases=points,train_word=train,E3_transfer=phase(train,seqs['E3']) is not None,lengths={k:len(v) for k,v in seqs.items()})
    for k,row in data.items():
        phases={c:out[c]['phases'][k] for c in out}
        for ciph in row[1:]:
            c=cls[ciph];w=out[c]['word'];assert w[phases[c]%len(w)]==ciph;phases[c]+=1
    total=sum(len(v['word']) for v in out.values())
    train=sum(len(v['train_word']) for v in out.values())
    print('full/train',total,train,'nontrivial',[(len(v['labels']),len(v['word']),v['E3_transfer']) for v in out.values() if len(v['labels'])>1])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(total=total,train=train,cycles=out,seed=2080,coordinates='raw zero-based header-inclusive, body raw1:end',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('static_notch_clock.py'),path.with_name('paperclip_hidden_predecessor.py'))}),indent=1))

if __name__=='__main__':main()
